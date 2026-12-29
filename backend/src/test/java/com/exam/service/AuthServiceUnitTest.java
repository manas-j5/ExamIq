package com.exam.service;

import com.exam.dto.AuthResponse;
import com.exam.dto.LoginRequest;
import com.exam.entity.Role;
import com.exam.entity.User;
import com.exam.repository.UserRepository;
import com.exam.security.JwtUtil;
import jakarta.validation.ConstraintViolation;
import jakarta.validation.Validation;
import jakarta.validation.Validator;
import jakarta.validation.ValidatorFactory;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.crypto.password.PasswordEncoder;

import java.util.Optional;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("Unit Tests - AuthService & LoginRequest Validation")
class AuthServiceUnitTest {

    @Mock
    private UserRepository userRepository;

    @Mock
    private PasswordEncoder passwordEncoder;

    @Mock
    private JwtUtil jwtUtil;

    @Mock
    private AuthenticationManager authenticationManager;

    @InjectMocks
    private AuthService authService;

    private static Validator validator;
    private User sampleActiveUser;

    @BeforeAll
    static void initValidator() {
        ValidatorFactory factory = Validation.buildDefaultValidatorFactory();
        validator = factory.getValidator();
    }

    @BeforeEach
    void setUp() {
        sampleActiveUser = new User();
        sampleActiveUser.setId(101L);
        sampleActiveUser.setName("QA Test Student");
        sampleActiveUser.setEmail("qa.unit@test.local");
        sampleActiveUser.setPassword("$2a$10$mockEncodedPasswordHash");
        sampleActiveUser.setRole(Role.STUDENT);
        sampleActiveUser.setActive(true);
    }

    @Test
    @DisplayName("UT01: AuthService.login - Valid login input returns AuthResponse with JWT")
    void ut01_loginValidCredentialsReturnsAuthResponse() {
        LoginRequest request = new LoginRequest();
        request.setEmail("qa.unit@test.local");
        request.setPassword("TestSecret#1");

        when(authenticationManager.authenticate(any(UsernamePasswordAuthenticationToken.class)))
                .thenReturn(new UsernamePasswordAuthenticationToken("qa.unit@test.local", null));
        when(userRepository.findByEmail("qa.unit@test.local"))
                .thenReturn(Optional.of(sampleActiveUser));
        when(jwtUtil.generateToken("qa.unit@test.local", "STUDENT", 101L))
                .thenReturn("mock-jwt-token-placeholder");

        AuthResponse response = authService.login(request);

        assertNotNull(response);
        assertEquals(101L, response.getId());
        assertEquals("QA Test Student", response.getName());
        assertEquals("qa.unit@test.local", response.getEmail());
        assertEquals("STUDENT", response.getRole());
        assertEquals("mock-jwt-token-placeholder", response.getToken());
        verify(authenticationManager, times(1)).authenticate(any(UsernamePasswordAuthenticationToken.class));
        verify(jwtUtil, times(1)).generateToken("qa.unit@test.local", "STUDENT", 101L);
    }

    @Test
    @DisplayName("UT02: AuthService.login - Incorrect password throws BadCredentialsException")
    void ut02_loginIncorrectPasswordThrowsBadCredentials() {
        LoginRequest request = new LoginRequest();
        request.setEmail("qa.unit@test.local");
        request.setPassword("WrongSecret#9");

        when(authenticationManager.authenticate(any(UsernamePasswordAuthenticationToken.class)))
                .thenThrow(new BadCredentialsException("Bad credentials"));

        assertThrows(BadCredentialsException.class, () -> authService.login(request));
        verify(userRepository, never()).findByEmail(any());
        verify(jwtUtil, never()).generateToken(any(), any(), any());
    }

    @Test
    @DisplayName("UT03: AuthService.login - Non-existing user throws IllegalArgumentException")
    void ut03_loginNonExistingUserThrowsIllegalArgument() {
        LoginRequest request = new LoginRequest();
        request.setEmail("missing.user@test.local");
        request.setPassword("TestSecret#1");

        when(authenticationManager.authenticate(any(UsernamePasswordAuthenticationToken.class)))
                .thenReturn(new UsernamePasswordAuthenticationToken("missing.user@test.local", null));
        when(userRepository.findByEmail("missing.user@test.local"))
                .thenReturn(Optional.empty());

        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class,
                () -> authService.login(request));
        assertEquals("User not found", ex.getMessage());
        verify(jwtUtil, never()).generateToken(any(), any(), any());
    }

    @Test
    @DisplayName("UT04: AuthService.login - Disabled user throws IllegalStateException")
    void ut04_loginDisabledUserThrowsIllegalState() {
        sampleActiveUser.setActive(false);

        LoginRequest request = new LoginRequest();
        request.setEmail("qa.unit@test.local");
        request.setPassword("TestSecret#1");

        when(authenticationManager.authenticate(any(UsernamePasswordAuthenticationToken.class)))
                .thenReturn(new UsernamePasswordAuthenticationToken("qa.unit@test.local", null));
        when(userRepository.findByEmail("qa.unit@test.local"))
                .thenReturn(Optional.of(sampleActiveUser));

        IllegalStateException ex = assertThrows(IllegalStateException.class,
                () -> authService.login(request));
        assertEquals("Account is disabled", ex.getMessage());
        verify(jwtUtil, never()).generateToken(any(), any(), any());
    }

    @Test
    @DisplayName("UT05: AuthService.login - Null request input throws NullPointerException")
    void ut05_loginNullInputThrowsNullPointerException() {
        assertThrows(NullPointerException.class, () -> authService.login(null));
        verifyNoInteractions(authenticationManager, userRepository, jwtUtil);
    }

    @Test
    @DisplayName("UT06: LoginRequest validation - Empty email and empty password fail Bean Validation")
    void ut06_emptyEmailAndPasswordFailValidation() {
        LoginRequest request = new LoginRequest();
        request.setEmail("");
        request.setPassword("");

        Set<ConstraintViolation<LoginRequest>> violations = validator.validate(request);

        assertEquals(2, violations.size());
        assertTrue(violations.stream().anyMatch(v -> v.getPropertyPath().toString().equals("email")
                && v.getMessage().equals("Email is required")));
        assertTrue(violations.stream().anyMatch(v -> v.getPropertyPath().toString().equals("password")
                && v.getMessage().equals("Password is required")));
    }

    @Test
    @DisplayName("UT07: LoginRequest validation - Malformed email fails @Email constraint")
    void ut07_invalidEmailFormatFailsValidation() {
        LoginRequest request = new LoginRequest();
        request.setEmail("invalid-email-format");
        request.setPassword("TestSecret#1");

        Set<ConstraintViolation<LoginRequest>> violations = validator.validate(request);

        assertEquals(1, violations.size());
        ConstraintViolation<LoginRequest> violation = violations.iterator().next();
        assertEquals("email", violation.getPropertyPath().toString());
        assertEquals("Invalid email format", violation.getMessage());
    }
}
