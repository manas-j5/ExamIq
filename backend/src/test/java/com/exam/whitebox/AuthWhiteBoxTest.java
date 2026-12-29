package com.exam.whitebox;

import com.exam.dto.AuthResponse;
import com.exam.dto.LoginRequest;
import com.exam.dto.RegisterRequest;
import com.exam.entity.Role;
import com.exam.entity.User;
import com.exam.repository.UserRepository;
import com.exam.security.CustomUserDetailsService;
import com.exam.security.JwtAuthFilter;
import com.exam.security.JwtUtil;
import com.exam.service.AuthService;
import io.jsonwebtoken.ExpiredJwtException;
import jakarta.servlet.FilterChain;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.util.ReflectionTestUtils;

import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("White Box Tests - Branch & Condition Coverage on Auth Module")
class AuthWhiteBoxTest {

    @Mock
    private UserRepository userRepository;

    @Mock
    private PasswordEncoder passwordEncoder;

    @Mock
    private JwtUtil jwtUtilMock;

    @Mock
    private AuthenticationManager authenticationManager;

    @InjectMocks
    private AuthService authService;

    @Mock
    private CustomUserDetailsService userDetailsService;

    @Mock
    private HttpServletRequest httpRequest;

    @Mock
    private HttpServletResponse httpResponse;

    @Mock
    private FilterChain filterChain;

    private JwtAuthFilter jwtAuthFilter;
    private JwtUtil realJwtUtil;

    @BeforeEach
    void setUp() {
        SecurityContextHolder.clearContext();
        jwtAuthFilter = new JwtAuthFilter(jwtUtilMock, userDetailsService);

        realJwtUtil = new JwtUtil();
        ReflectionTestUtils.setField(realJwtUtil, "secret",
                "TestOnlyJwtSecretKeyMustBeAtLeast256BitsLongForHS256Testing2026");
        ReflectionTestUtils.setField(realJwtUtil, "expiration", 3600000L);
    }

    @AfterEach
    void tearDown() {
        SecurityContextHolder.clearContext();
    }

    // --- Branch Tests for AuthService.register (lines 32-40) ---

    @Test
    @DisplayName("WB01: AuthService.register - confirmPassword == null (outer IF false), unique email (second IF false)")
    void wb01_registerNullConfirmPasswordSavesStudent() {
        RegisterRequest req = new RegisterRequest();
        req.setName("WB Student");
        req.setEmail("wb01@test.local");
        req.setPassword("Pass123!");
        req.setConfirmPassword(null);

        when(userRepository.existsByEmail("wb01@test.local")).thenReturn(false);
        when(passwordEncoder.encode("Pass123!")).thenReturn("encoded");
        when(userRepository.save(any(User.class))).thenAnswer(inv -> {
            User u = inv.getArgument(0);
            u.setId(1L);
            return u;
        });
        when(jwtUtilMock.generateToken("wb01@test.local", "STUDENT", 1L)).thenReturn("wb-token");

        AuthResponse res = authService.register(req);

        assertEquals("STUDENT", res.getRole());
        assertEquals("wb-token", res.getToken());
    }

    @Test
    @DisplayName("WB02: AuthService.register - confirmPassword non-blank & mismatch (outer IF true, inner IF true)")
    void wb02_registerPasswordMismatchThrows() {
        RegisterRequest req = new RegisterRequest();
        req.setName("WB Student");
        req.setEmail("wb02@test.local");
        req.setPassword("Pass123!");
        req.setConfirmPassword("Different123!");

        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class,
                () -> authService.register(req));
        assertEquals("Passwords do not match", ex.getMessage());
        verify(userRepository, never()).existsByEmail(any());
    }

    @Test
    @DisplayName("WB03: AuthService.register - confirmPassword matches (inner IF false) & duplicate email (second IF true)")
    void wb03_registerMatchingConfirmPasswordDuplicateEmailThrows() {
        RegisterRequest req = new RegisterRequest();
        req.setName("WB Student");
        req.setEmail("wb03@test.local");
        req.setPassword("Pass123!");
        req.setConfirmPassword("Pass123!");

        when(userRepository.existsByEmail("wb03@test.local")).thenReturn(true);

        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class,
                () -> authService.register(req));
        assertEquals("Email is already registered", ex.getMessage());
        verify(userRepository, never()).save(any());
    }

    @Test
    @DisplayName("WB04: AuthService.register - confirmPassword blank (short-circuit !isBlank() false)")
    void wb04_registerBlankConfirmPasswordSkipsComparison() {
        RegisterRequest req = new RegisterRequest();
        req.setName("WB Student");
        req.setEmail("wb04@test.local");
        req.setPassword("Pass123!");
        req.setConfirmPassword("   ");

        when(userRepository.existsByEmail("wb04@test.local")).thenReturn(false);
        when(passwordEncoder.encode("Pass123!")).thenReturn("encoded");
        when(userRepository.save(any(User.class))).thenAnswer(inv -> {
            User u = inv.getArgument(0);
            u.setId(4L);
            return u;
        });
        when(jwtUtilMock.generateToken("wb04@test.local", "STUDENT", 4L)).thenReturn("wb04-token");

        AuthResponse res = authService.register(req);

        assertEquals(4L, res.getId());
        assertEquals("wb04-token", res.getToken());
    }

    // --- Branch Tests for AuthService.login (lines 60-65) ---

    @Test
    @DisplayName("WB05: AuthService.login - userRepository empty branch throws IllegalArgumentException")
    void wb05_loginRepositoryEmptyBranch() {
        LoginRequest req = new LoginRequest();
        req.setEmail("wb05@test.local");
        req.setPassword("Pass123!");

        when(authenticationManager.authenticate(any())).thenReturn(null);
        when(userRepository.findByEmail("wb05@test.local")).thenReturn(Optional.empty());

        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class,
                () -> authService.login(req));
        assertEquals("User not found", ex.getMessage());
    }

    @Test
    @DisplayName("WB06: AuthService.login - !user.isActive() TRUE branch throws IllegalStateException")
    void wb06_loginInactiveUserBranchTrue() {
        User inactive = new User();
        inactive.setId(6L);
        inactive.setEmail("wb06@test.local");
        inactive.setRole(Role.STUDENT);
        inactive.setActive(false);

        LoginRequest req = new LoginRequest();
        req.setEmail("wb06@test.local");
        req.setPassword("Pass123!");

        when(authenticationManager.authenticate(any())).thenReturn(null);
        when(userRepository.findByEmail("wb06@test.local")).thenReturn(Optional.of(inactive));

        IllegalStateException ex = assertThrows(IllegalStateException.class,
                () -> authService.login(req));
        assertEquals("Account is disabled", ex.getMessage());
    }

    @Test
    @DisplayName("WB07: AuthService.login - !user.isActive() FALSE branch generates token")
    void wb07_loginActiveUserBranchFalse() {
        User active = new User();
        active.setId(7L);
        active.setName("Active WB");
        active.setEmail("wb07@test.local");
        active.setRole(Role.ADMIN);
        active.setActive(true);

        LoginRequest req = new LoginRequest();
        req.setEmail("wb07@test.local");
        req.setPassword("Pass123!");

        when(authenticationManager.authenticate(any())).thenReturn(null);
        when(userRepository.findByEmail("wb07@test.local")).thenReturn(Optional.of(active));
        when(jwtUtilMock.generateToken("wb07@test.local", "ADMIN", 7L)).thenReturn("wb07-token");

        AuthResponse res = authService.login(req);
        assertEquals("ADMIN", res.getRole());
        assertEquals("wb07-token", res.getToken());
    }

    // --- Branch Tests for JwtAuthFilter.doFilterInternal (lines 34-58) ---

    @Test
    @DisplayName("WB08: JwtAuthFilter - authHeader == null triggers early return branch")
    void wb08_filterNullHeaderEarlyReturn() throws Exception {
        when(httpRequest.getHeader("Authorization")).thenReturn(null);

        jwtAuthFilter.doFilter(httpRequest, httpResponse, filterChain);

        assertNull(SecurityContextHolder.getContext().getAuthentication());
        verify(filterChain, times(1)).doFilter(httpRequest, httpResponse);
        verifyNoInteractions(jwtUtilMock, userDetailsService);
    }

    @Test
    @DisplayName("WB09: JwtAuthFilter - non-Bearer authHeader triggers early return (!startsWith('Bearer '))")
    void wb09_filterNonBearerHeaderEarlyReturn() throws Exception {
        when(httpRequest.getHeader("Authorization")).thenReturn("Basic dXNlcjpwYXNz");

        jwtAuthFilter.doFilter(httpRequest, httpResponse, filterChain);

        assertNull(SecurityContextHolder.getContext().getAuthentication());
        verify(filterChain, times(1)).doFilter(httpRequest, httpResponse);
        verifyNoInteractions(jwtUtilMock, userDetailsService);
    }

    @Test
    @DisplayName("WB10: JwtAuthFilter - Valid Bearer token & validateToken TRUE populates SecurityContext")
    void wb10_filterValidBearerSetsAuthentication() throws Exception {
        UserDetails details = org.springframework.security.core.userdetails.User
                .withUsername("wb10@test.local")
                .password("encoded")
                .authorities("ROLE_STUDENT")
                .build();

        when(httpRequest.getHeader("Authorization")).thenReturn("Bearer valid.token.value");
        when(jwtUtilMock.extractEmail("valid.token.value")).thenReturn("wb10@test.local");
        when(userDetailsService.loadUserByUsername("wb10@test.local")).thenReturn(details);
        when(jwtUtilMock.validateToken("valid.token.value", details)).thenReturn(true);

        jwtAuthFilter.doFilter(httpRequest, httpResponse, filterChain);

        assertNotNull(SecurityContextHolder.getContext().getAuthentication());
        assertEquals("wb10@test.local", SecurityContextHolder.getContext().getAuthentication().getName());
        verify(filterChain, times(1)).doFilter(httpRequest, httpResponse);
    }

    @Test
    @DisplayName("WB11: JwtAuthFilter - Valid Bearer format & validateToken FALSE skips SecurityContext")
    void wb11_filterInvalidTokenSkipsAuthentication() throws Exception {
        UserDetails details = org.springframework.security.core.userdetails.User
                .withUsername("wb11@test.local")
                .password("encoded")
                .authorities("ROLE_STUDENT")
                .build();

        when(httpRequest.getHeader("Authorization")).thenReturn("Bearer stale.token.value");
        when(jwtUtilMock.extractEmail("stale.token.value")).thenReturn("wb11@test.local");
        when(userDetailsService.loadUserByUsername("wb11@test.local")).thenReturn(details);
        when(jwtUtilMock.validateToken("stale.token.value", details)).thenReturn(false);

        jwtAuthFilter.doFilter(httpRequest, httpResponse, filterChain);

        assertNull(SecurityContextHolder.getContext().getAuthentication());
        verify(filterChain, times(1)).doFilter(httpRequest, httpResponse);
    }

    @Test
    @DisplayName("WB12: JwtAuthFilter - Malformed JWT enters catch(Exception) block and continues filterChain")
    void wb12_filterMalformedTokenEntersCatchBlock() throws Exception {
        when(httpRequest.getHeader("Authorization")).thenReturn("Bearer malformed-jwt");
        when(jwtUtilMock.extractEmail("malformed-jwt")).thenThrow(new RuntimeException("Malformed JWT"));

        jwtAuthFilter.doFilter(httpRequest, httpResponse, filterChain);

        assertNull(SecurityContextHolder.getContext().getAuthentication());
        verify(filterChain, times(1)).doFilter(httpRequest, httpResponse);
    }

    // --- Branch Tests for JwtUtil.validateToken (lines 74-77) ---

    @Test
    @DisplayName("WB13: JwtUtil.validateToken - Username mismatch returns false (short-circuit && left false)")
    void wb13_jwtValidateTokenUsernameMismatchReturnsFalse() {
        String token = realJwtUtil.generateToken("owner@test.local", "STUDENT", 10L);
        UserDetails otherUser = org.springframework.security.core.userdetails.User
                .withUsername("other@test.local")
                .password("x")
                .authorities("ROLE_STUDENT")
                .build();

        assertFalse(realJwtUtil.validateToken(token, otherUser));
    }

    @Test
    @DisplayName("WB14: JwtUtil.validateToken - Expired token throws ExpiredJwtException in JJWT parser")
    void wb14_jwtValidateExpiredTokenThrowsExpiredJwtException() {
        ReflectionTestUtils.setField(realJwtUtil, "expiration", -1000L);
        String expiredToken = realJwtUtil.generateToken("owner@test.local", "STUDENT", 10L);
        UserDetails owner = org.springframework.security.core.userdetails.User
                .withUsername("owner@test.local")
                .password("x")
                .authorities("ROLE_STUDENT")
                .build();

        assertThrows(ExpiredJwtException.class, () -> realJwtUtil.validateToken(expiredToken, owner));
    }
}
