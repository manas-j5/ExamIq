package com.exam.security;

import com.exam.entity.Role;
import com.exam.entity.User;
import com.exam.repository.UserRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.test.util.ReflectionTestUtils;

import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
@DisplayName("Unit Tests - CustomUserDetailsService & JwtUtil")
class SecurityAuthUnitTest {

    @Mock
    private UserRepository userRepository;

    @InjectMocks
    private CustomUserDetailsService customUserDetailsService;

    private JwtUtil jwtUtil;
    private User sampleUser;

    @BeforeEach
    void setUp() {
        jwtUtil = new JwtUtil();
        ReflectionTestUtils.setField(jwtUtil, "secret",
                "TestOnlyJwtSecretKeyMustBeAtLeast256BitsLongForHS256Testing2026");
        ReflectionTestUtils.setField(jwtUtil, "expiration", 3600000L);

        sampleUser = new User();
        sampleUser.setId(55L);
        sampleUser.setName("QA Security Student");
        sampleUser.setEmail("qa.security@test.local");
        sampleUser.setPassword("$2a$10$mockEncodedHash");
        sampleUser.setRole(Role.STUDENT);
        sampleUser.setActive(true);
    }

    @Test
    @DisplayName("UT08: CustomUserDetailsService.loadUserByUsername - Existing active user returns UserDetails")
    void ut08_loadExistingUserReturnsUserDetails() {
        when(userRepository.findByEmail("qa.security@test.local"))
                .thenReturn(Optional.of(sampleUser));

        UserDetails details = customUserDetailsService.loadUserByUsername("qa.security@test.local");

        assertNotNull(details);
        assertEquals("qa.security@test.local", details.getUsername());
        assertEquals("$2a$10$mockEncodedHash", details.getPassword());
        assertTrue(details.isEnabled());
        assertTrue(details.getAuthorities().stream()
                .anyMatch(a -> a.getAuthority().equals("ROLE_STUDENT")));
    }

    @Test
    @DisplayName("UT09: CustomUserDetailsService.loadUserByUsername - Unknown email throws UsernameNotFoundException")
    void ut09_loadUnknownUserThrowsUsernameNotFoundException() {
        when(userRepository.findByEmail("unknown@test.local"))
                .thenReturn(Optional.empty());

        UsernameNotFoundException ex = assertThrows(UsernameNotFoundException.class,
                () -> customUserDetailsService.loadUserByUsername("unknown@test.local"));
        assertEquals("User not found with email: unknown@test.local", ex.getMessage());
    }

    @Test
    @DisplayName("UT10: JwtUtil.generateToken & validateToken - Generates valid claims and validates matching user")
    void ut10_generateAndValidateJwtClaims() {
        String token = jwtUtil.generateToken("qa.security@test.local", "FACULTY", 55L);

        assertNotNull(token);
        assertEquals(3, token.split("\\.").length);
        assertEquals("qa.security@test.local", jwtUtil.extractEmail(token));
        assertEquals("FACULTY", jwtUtil.extractRole(token));
        assertEquals(55L, jwtUtil.extractUserId(token));
        assertFalse(jwtUtil.isTokenExpired(token));

        UserDetails userDetails = org.springframework.security.core.userdetails.User
                .withUsername("qa.security@test.local")
                .password("ignored")
                .authorities("ROLE_FACULTY")
                .build();

        assertTrue(jwtUtil.validateToken(token, userDetails));
    }
}
