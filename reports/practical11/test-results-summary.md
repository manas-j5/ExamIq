# Practical 11 — Test Results Summary (Login / Authentication Module)

**Project:** Digital Exam Management System  
**Module Under Test:** Login / Authentication Module (`AuthController`, `AuthService`, `CustomUserDetailsService`, `JwtUtil`, `JwtAuthFilter`, `SecurityConfig`, `LoginRequest`, `GlobalExceptionHandler`, `Login.jsx`, `AuthContext.jsx`, `api.js`)  
**Execution Date:** 2026-12-03  
**Maven Command Executed:** `mvn test -B` (via cached Maven wrapper distribution `apache-maven-3.9.6` on Java `22.0.1`)  
**Archived Surefire Reports:** `reports/practical11/surefire-reports/`

---

## 1. Execution Totals

| Test Suite | Test File | Tests Run | Passed | Failed | Errors | Skipped | Time Elapsed |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Unit Tests (Service & Validation) | `com.exam.service.AuthServiceUnitTest` | 7 | 7 | 0 | 0 | 0 | 0.386 s |
| Unit Tests (Security & JWT) | `com.exam.security.SecurityAuthUnitTest` | 3 | 3 | 0 | 0 | 0 | 0.673 s |
| Integration Tests (MockMvc + H2) | `com.exam.integration.AuthIntegrationTest` | 6 | 6 | 0 | 0 | 0 | 15.720 s |
| White Box Tests (Branch/Condition) | `com.exam.whitebox.AuthWhiteBoxTest` | 14 | 14 | 0 | 0 | 0 | 0.504 s |
| **Backend Total** | **4 Test Classes** | **30** | **30** | **0** | **0** | **0** | **17.283 s** |
| Frontend React UI (`Login.jsx`) | *Not Present in `package.json`* | 0 | 0 | 0 | 0 | 0 | NOT EXECUTED |

---

## 2. Phase 1 — Inspected Source Code & Selected Methods

1. **`AuthController.login(LoginRequest request)`** — `backend/src/main/java/com/exam/controller/AuthController.java` (lines 29–33): Exposes `POST /api/auth/login`, applies `@Valid`, delegates to `authService.login(request)`, returns `ResponseEntity<AuthResponse>`.
2. **`AuthService.login(LoginRequest request)`** — `backend/src/main/java/com/exam/service/AuthService.java` (lines 55–69): Authenticates via `AuthenticationManager`, loads `User` from `UserRepository.findByEmail`, checks `!user.isActive()`, generates JWT, returns `AuthResponse`.
3. **`AuthService.register(RegisterRequest request)`** — `backend/src/main/java/com/exam/service/AuthService.java` (lines 31–53): Validates optional `confirmPassword` match, checks duplicate email via `existsByEmail`, hashes password with `BCryptPasswordEncoder`, persists `Role.STUDENT` user, returns `AuthResponse`.
4. **`CustomUserDetailsService.loadUserByUsername(String email)`** — `backend/src/main/java/com/exam/security/CustomUserDetailsService.java` (lines 23–34): Loads `User` by email, throws `UsernameNotFoundException` if absent, maps `user.isActive()` to `enabled` and `Role` to `ROLE_<NAME>`.
5. **`JwtUtil.generateToken(String email, String role, Long userId)` & `validateToken(String token, UserDetails userDetails)`** — `backend/src/main/java/com/exam/security/JwtUtil.java` (lines 28–39, 74–77): Signs HS256 JWT with `sub`, `role`, `userId`, and validates subject match and non-expiration.
6. **`JwtAuthFilter.doFilterInternal(...)`** — `backend/src/main/java/com/exam/security/JwtAuthFilter.java` (lines 28–59): Inspects `Authorization: Bearer ...` header, validates JWT, populates `SecurityContextHolder`, or catches invalid token exceptions and continues filter chain.
7. **`Login.jsx` `handleLogin(e)` & `AuthContext.jsx` `login(email, password)`** — `frontend/src/pages/Login.jsx` (lines 15–42), `frontend/src/context/AuthContext.jsx` (lines 28–39), `frontend/src/services/api.js` (lines 45–48): Submits `{ email, password }` to `POST /api/auth/login`, stores `exam_token` and `exam_user` in `localStorage`, and navigates to role dashboard.

---

## 3. Phase 2 — Unit Test Results (`UT01`–`UT10`)

| Test ID | Function | Input | Expected Output | Actual Output | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| UT01 | `AuthService.login` | Valid email & password for active mocked `STUDENT` | Returns `AuthResponse` with id `101`, email, role `STUDENT`, and generated JWT | Returned `AuthResponse` with id `101`, role `STUDENT`, mocked token; verified 1x `authenticate` & `generateToken` | PASS |
| UT02 | `AuthService.login` | Valid email + wrong password (`AuthenticationManager` throws `BadCredentialsException`) | Throws `BadCredentialsException`; repository & JWT never called | Threw `BadCredentialsException`; `userRepository` & `jwtUtil` had 0 interactions | PASS |
| UT03 | `AuthService.login` | Non-existing email (`findByEmail` returns empty) | Throws `IllegalArgumentException("User not found")` | Threw `IllegalArgumentException` with message `"User not found"` | PASS |
| UT04 | `AuthService.login` | Active=false user (`user.isActive() == false`) | Throws `IllegalStateException("Account is disabled")` | Threw `IllegalStateException` with message `"Account is disabled"` | PASS |
| UT05 | `AuthService.login` | `null` `LoginRequest` | Throws `NullPointerException` before touching dependencies | Threw `NullPointerException`; zero interactions with mocks | PASS |
| UT06 | `LoginRequest` Bean Validation | `email=""`, `password=""` | 2 constraint violations: `"Email is required"`, `"Password is required"` | Exactly 2 violations returned with matching fields & messages | PASS |
| UT07 | `LoginRequest` Bean Validation | `email="invalid-email-format"`, valid password | 1 constraint violation on `email`: `"Invalid email format"` | 1 violation on `email` with `"Invalid email format"` | PASS |
| UT08 | `CustomUserDetailsService.loadUserByUsername` | Existing active user email | `UserDetails` with matching username, encoded password, `enabled=true`, `ROLE_STUDENT` | Returned `UserDetails` matching all fields and `ROLE_STUDENT` authority | PASS |
| UT09 | `CustomUserDetailsService.loadUserByUsername` | Unknown email `"unknown@test.local"` | Throws `UsernameNotFoundException("User not found with email: unknown@test.local")` | Threw `UsernameNotFoundException` with exact expected message | PASS |
| UT10 | `JwtUtil.generateToken` & `validateToken` | `("qa.security@test.local", "FACULTY", 55L)` | 3-part HS256 JWT; extracted claims match; `validateToken` returns `true` | 3-part JWT; extracted email, role `FACULTY`, userId `55`; `validateToken == true` | PASS |

---

## 4. Phase 3 — Integration Test Results (`IT01`–`IT07`)

| Test ID | Components Tested | Scenario | Expected Output | Actual Output | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| IT01 | `AuthController` + `AuthService` + `UserRepository` + `PasswordEncoder` + `JwtUtil` | `POST /api/auth/login` with isolated active test user (`qa.integration.student@test.local`) | HTTP `200 OK`, JSON `{ id, name, email, role:"STUDENT", token }` | HTTP `200 OK`, matched user id/name/email/role and non-blank 3-segment JWT | PASS |
| IT02 | `AuthController` + `AuthenticationManager` + `GlobalExceptionHandler` | `POST /api/auth/login` with wrong password | HTTP `401 Unauthorized`, JSON `status: 401`, `message: "Invalid email or password"` | HTTP `401 Unauthorized` with exact JSON status and message | PASS |
| IT03 | `AuthController` + `CustomUserDetailsService` + `GlobalExceptionHandler` | `POST /api/auth/login` with non-existing email | HTTP `401 Unauthorized`, JSON `status: 401`, `message: "Invalid email or password"` | HTTP `401 Unauthorized` with exact JSON status and message | PASS |
| IT04 | `AuthController` + `CustomUserDetailsService` + `GlobalExceptionHandler` | `POST /api/auth/login` with disabled isolated user (`active=false`) | HTTP `403 Forbidden`, JSON `status: 403`, `message: "Account is disabled"` | HTTP `403 Forbidden` with exact JSON status and message | PASS |
| IT05 | `AuthController` + Bean Validation (`@Valid`) + `GlobalExceptionHandler` | `POST /api/auth/login` with empty email and password | HTTP `400 Bad Request`, `message: "Validation failed"`, field errors for `email` & `password` | HTTP `400 Bad Request` with exact field errors in `errors` map | PASS |
| IT06 | `AuthController` + `JwtAuthFilter` + `SecurityConfig` + `StudentController`/`AdminController` | Use login JWT as `Bearer` token to call `GET /api/student/profile` and `GET /api/admin/dashboard` | `200 OK` on `/api/student/profile`; `403 Forbidden` on `/api/admin/dashboard` | `200 OK` with student profile JSON; `403 Forbidden` on admin dashboard | PASS |
| IT07 | Frontend (`Login.jsx`, `AuthContext.jsx`, `api.js`) + Backend Login API | Execute automated React UI login & redirect test | Verify form validation, `POST /api/auth/login` call, `localStorage` persistence, and dashboard navigation | Backend API contract verified via IT01/IT06; React UI test **NOT EXECUTED** (no JS test framework in `frontend/package.json`) | NOT EXECUTED |

---

## 5. Phase 4 — White Box Test Results (`WB01`–`WB14`)

| Test ID | Branch Tested | Input Condition | Expected Output | Actual Output | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| WB01 | `AuthService.register`: outer `if` FALSE (`confirmPassword == null`), duplicate `if` FALSE | `confirmPassword = null`, unique email | Skips mismatch check, saves `STUDENT` user, returns `AuthResponse` | Saved `STUDENT` and returned `AuthResponse` with `wb-token` | PASS |
| WB02 | `AuthService.register`: outer `if` TRUE, inner `if` TRUE (`!password.equals(confirmPassword)`) | `confirmPassword = "Different123!"` | Throws `IllegalArgumentException("Passwords do not match")`; skips `existsByEmail` | Threw `IllegalArgumentException("Passwords do not match")`; `existsByEmail` never called | PASS |
| WB03 | `AuthService.register`: outer `if` TRUE, inner `if` FALSE, second `if` TRUE (`existsByEmail`) | Matching `confirmPassword`, existing email | Passes password check, throws `IllegalArgumentException("Email is already registered")` | Threw `IllegalArgumentException("Email is already registered")`; `save` never called | PASS |
| WB04 | `AuthService.register`: outer `if` short-circuit FALSE (`!isBlank() == false`) | `confirmPassword = "   "`, unique email | Skips mismatch check, creates user, returns `AuthResponse` | Saved user id `4` and returned `wb04-token` | PASS |
| WB05 | `AuthService.login`: `findByEmail(...).orElseThrow` branch | `findByEmail` returns `Optional.empty()` | Throws `IllegalArgumentException("User not found")` | Threw `IllegalArgumentException("User not found")` | PASS |
| WB06 | `AuthService.login`: `if (!user.isActive())` TRUE branch | Mocked auth succeeds, `user.isActive() == false` | Throws `IllegalStateException("Account is disabled")` | Threw `IllegalStateException("Account is disabled")` | PASS |
| WB07 | `AuthService.login`: `if (!user.isActive())` FALSE branch | Mocked auth succeeds, `user.isActive() == true` | Generates JWT and returns `AuthResponse` | Returned `AuthResponse` with `ADMIN` role and `wb07-token` | PASS |
| WB08 | `JwtAuthFilter.doFilterInternal`: `authHeader == null` branch | Request has no `Authorization` header | Early return after `filterChain.doFilter`; `SecurityContext` stays null | `SecurityContext` null; `filterChain.doFilter` called 1x | PASS |
| WB09 | `JwtAuthFilter.doFilterInternal`: `!authHeader.startsWith("Bearer ")` branch | `Authorization: Basic dXNlcjpwYXNz` | Early return after `filterChain.doFilter`; `jwtUtil` not called | `SecurityContext` null; zero interactions with `jwtUtil` | PASS |
| WB10 | `JwtAuthFilter.doFilterInternal`: `email != null && auth == null && validateToken == true` | Valid `Bearer` token and matching `UserDetails` | Sets `UsernamePasswordAuthenticationToken` in `SecurityContextHolder` | `Authentication` populated with `wb10@test.local`; filter chain continued | PASS |
| WB11 | `JwtAuthFilter.doFilterInternal`: `validateToken == false` branch | `Bearer` token fails `jwtUtil.validateToken` | Does not set authentication; continues filter chain | `SecurityContext` remained null; filter chain continued | PASS |
| WB12 | `JwtAuthFilter.doFilterInternal`: `catch (Exception e)` branch | `jwtUtil.extractEmail` throws `RuntimeException("Malformed JWT")` | Catches exception, logs error, leaves `SecurityContext` null, continues filter chain | Error logged (`JWT authentication error: Malformed JWT`); `SecurityContext` null; chain continued | PASS |
| WB13 | `JwtUtil.validateToken`: `email.equals(...)` FALSE (short-circuit `&&`) | Valid token for `owner@test.local`, `UserDetails` for `other@test.local` | Returns `false` | Returned `false` | PASS |
| WB14 | `JwtUtil.validateToken`: expired token condition | Token signed with negative expiration (`-1000L`) | Throws `ExpiredJwtException` during `extractEmail` / `extractAllClaims` | Threw `ExpiredJwtException` as expected from JJWT parser | PASS |

### Coverage Tool Status & Minimum Required Configuration
- **JaCoCo:** Not configured in `backend/pom.xml`, so numeric bytecode coverage percentages are **NOT MEASURED** by a coverage tool. Based on manual branch inspection, all targeted conditional branches in `AuthService.register` (4/4 outcomes), `AuthService.login` (3/3 outcomes), `JwtAuthFilter.doFilterInternal` (5/5 inspected decision outcomes), and `JwtUtil.validateToken` (3/3 outcomes across UT10/WB13/WB14) were exercised.
- **Minimum JaCoCo Setup (Maven `backend/pom.xml`):** Add `jacoco-maven-plugin` (`0.8.12`) under `<build><plugins>` with `prepare-agent` and `report` executions, then run `mvn test jacoco:report` (outputs to `backend/target/site/jacoco/index.html`).
- **Minimum Frontend Test Setup (`frontend/package.json`):** Add `vitest`, `@testing-library/react`, `@testing-library/jest-dom`, and `jsdom` as `devDependencies` with `"test": "vitest run"` script.

---

## 6. Phase 6 — Screenshot Evidence Checklist (Manual Capture Guide)

Capture and insert these 8 screenshots into your practical submission:
1. **Project Folder Structure:** IDE explorer showing `backend/src/main/java/com/exam/...`, `backend/src/test/java/com/exam/...`, and `frontend/src/...`.
2. **Authentication Source Code & Selected Methods:** Editor open on `AuthService.java` (`login` and `register`) and `AuthController.java` (`login`).
3. **Unit Test Execution Results:** Terminal or IDE test runner showing `AuthServiceUnitTest` (7/7) and `SecurityAuthUnitTest` (3/3) passing, plus `mvn test -B` total summary (`Tests run: 30, Failures: 0, Errors: 0, Skipped: 0`).
4. **Successful Integration Test / API Response:** Either `AuthIntegrationTest` (`IT01`) passing in IDE / terminal, or Postman/Insomnia `POST http://localhost:8080/api/auth/login` returning `200 OK` with `{ token, id, name, email, role }`.
5. **Failed Login Integration Test / API Response:** `AuthIntegrationTest` (`IT02`–`IT05`) or API call to `POST /api/auth/login` with wrong password returning `401 Unauthorized` (`"Invalid email or password"`).
6. **Successful Frontend Login / Dashboard:** Browser showing `Login.jsx` sign-in page and redirected role dashboard (`/student/dashboard` or `/admin/dashboard`) after login.
7. **Conditional Statement Used for White Box Testing:** Editor open on `AuthService.java` (lines 32–40 & 60–65) and `JwtAuthFilter.java` (lines 34–58) highlighting the multi-branch `if` conditions.
8. **Branch Coverage Report (Optional / Pending Setup):** Placeholder noting JaCoCo is not yet enabled in `pom.xml`, or screenshot of `backend/target/site/jacoco/index.html` after adding `jacoco-maven-plugin`.
