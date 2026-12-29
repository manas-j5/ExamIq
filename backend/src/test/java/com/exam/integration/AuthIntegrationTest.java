package com.exam.integration;

import com.exam.entity.Role;
import com.exam.entity.User;
import com.exam.repository.UserRepository;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

import java.util.Map;

import static org.hamcrest.Matchers.*;
import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
@DisplayName("Integration Tests - Authentication & Login Flow")
class AuthIntegrationTest {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private UserRepository userRepository;

    @Autowired
    private PasswordEncoder passwordEncoder;

    @Autowired
    private ObjectMapper objectMapper;

    private static final String ACTIVE_EMAIL = "qa.integration.student@test.local";
    private static final String DISABLED_EMAIL = "qa.integration.disabled@test.local";
    private static final String TEST_CREDENTIAL = "QaTestPass#2026";

    private User activeTestStudent;
    private User disabledTestStudent;

    @BeforeEach
    void setUpIsolatedUsers() {
        cleanupTestUsers();

        activeTestStudent = new User();
        activeTestStudent.setName("Integration Test Student");
        activeTestStudent.setEmail(ACTIVE_EMAIL);
        activeTestStudent.setPassword(passwordEncoder.encode(TEST_CREDENTIAL));
        activeTestStudent.setRole(Role.STUDENT);
        activeTestStudent.setActive(true);
        activeTestStudent = userRepository.save(activeTestStudent);

        disabledTestStudent = new User();
        disabledTestStudent.setName("Integration Disabled User");
        disabledTestStudent.setEmail(DISABLED_EMAIL);
        disabledTestStudent.setPassword(passwordEncoder.encode(TEST_CREDENTIAL));
        disabledTestStudent.setRole(Role.STUDENT);
        disabledTestStudent.setActive(false);
        disabledTestStudent = userRepository.save(disabledTestStudent);
    }

    @AfterEach
    void cleanupTestUsers() {
        userRepository.findByEmail(ACTIVE_EMAIL).ifPresent(userRepository::delete);
        userRepository.findByEmail(DISABLED_EMAIL).ifPresent(userRepository::delete);
    }

    @Test
    @DisplayName("IT01: POST /api/auth/login - Valid isolated test user returns 200 OK with JWT & user payload")
    void it01_validLoginReturnsJwtAndUserDetails() throws Exception {
        String payload = objectMapper.writeValueAsString(
                Map.of("email", ACTIVE_EMAIL, "password", TEST_CREDENTIAL)
        );

        MvcResult result = mockMvc.perform(post("/api/auth/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(payload))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id").value(activeTestStudent.getId()))
                .andExpect(jsonPath("$.name").value("Integration Test Student"))
                .andExpect(jsonPath("$.email").value(ACTIVE_EMAIL))
                .andExpect(jsonPath("$.role").value("STUDENT"))
                .andExpect(jsonPath("$.token", not(blankOrNullString())))
                .andReturn();

        JsonNode body = objectMapper.readTree(result.getResponse().getContentAsString());
        String jwt = body.get("token").asText();
        assertEquals(3, jwt.split("\\.").length, "Returned token must be a compact 3-segment JWT");
    }

    @Test
    @DisplayName("IT02: POST /api/auth/login - Incorrect password returns 401 Unauthorized")
    void it02_incorrectPasswordReturns401() throws Exception {
        String payload = objectMapper.writeValueAsString(
                Map.of("email", ACTIVE_EMAIL, "password", "IncorrectPass#999")
        );

        mockMvc.perform(post("/api/auth/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(payload))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.status").value(401))
                .andExpect(jsonPath("$.message").value("Invalid email or password"));
    }

    @Test
    @DisplayName("IT03: POST /api/auth/login - Non-existing user returns 401 Unauthorized")
    void it03_nonExistingUserReturns401() throws Exception {
        String payload = objectMapper.writeValueAsString(
                Map.of("email", "nobody.here@test.local", "password", TEST_CREDENTIAL)
        );

        mockMvc.perform(post("/api/auth/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(payload))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.status").value(401))
                .andExpect(jsonPath("$.message").value("Invalid email or password"));
    }

    @Test
    @DisplayName("IT04: POST /api/auth/login - Disabled user returns 403 Forbidden")
    void it04_disabledUserReturns403() throws Exception {
        String payload = objectMapper.writeValueAsString(
                Map.of("email", DISABLED_EMAIL, "password", TEST_CREDENTIAL)
        );

        mockMvc.perform(post("/api/auth/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(payload))
                .andExpect(status().isForbidden())
                .andExpect(jsonPath("$.status").value(403))
                .andExpect(jsonPath("$.message").value("Account is disabled"));
    }

    @Test
    @DisplayName("IT05: POST /api/auth/login - Empty email and password returns 400 Validation failed")
    void it05_emptyCredentialsReturn400ValidationError() throws Exception {
        String payload = objectMapper.writeValueAsString(
                Map.of("email", "", "password", "")
        );

        mockMvc.perform(post("/api/auth/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(payload))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.status").value(400))
                .andExpect(jsonPath("$.message").value("Validation failed"))
                .andExpect(jsonPath("$.errors.email").value("Email is required"))
                .andExpect(jsonPath("$.errors.password").value("Password is required"));
    }

    @Test
    @DisplayName("IT06: Login JWT + JwtAuthFilter + RBAC - Token grants /api/student/profile and blocks /api/admin/dashboard")
    void it06_jwtGrantsStudentEndpointAndEnforcesRole() throws Exception {
        String loginPayload = objectMapper.writeValueAsString(
                Map.of("email", ACTIVE_EMAIL, "password", TEST_CREDENTIAL)
        );

        MvcResult loginResult = mockMvc.perform(post("/api/auth/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(loginPayload))
                .andExpect(status().isOk())
                .andReturn();

        String jwt = objectMapper.readTree(loginResult.getResponse().getContentAsString())
                .get("token").asText();

        // Student endpoint succeeds with valid student JWT (matches frontend AuthContext/api.js Bearer flow)
        mockMvc.perform(get("/api/student/profile")
                        .header("Authorization", "Bearer " + jwt))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.email").value(ACTIVE_EMAIL))
                .andExpect(jsonPath("$.role").value("STUDENT"));

        // Admin endpoint rejects student JWT with 403 Forbidden
        mockMvc.perform(get("/api/admin/dashboard")
                        .header("Authorization", "Bearer " + jwt))
                .andExpect(status().isForbidden());
    }
}
