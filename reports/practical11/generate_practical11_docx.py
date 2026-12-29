#!/usr/bin/env python3
"""
Generate Practical 11 Report:
reports/Practical_11_Unit_Integration_WhiteBox_Testing.docx
"""

from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn


NAVY = RGBColor(20, 48, 92)
DARK_TEXT = RGBColor(38, 38, 38)
MUTED_TEXT = RGBColor(100, 110, 125)
PASS_GREEN = RGBColor(21, 115, 71)
WARN_AMBER = RGBColor(168, 98, 0)


def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_heading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(13)
    run.font.color.rgb = NAVY
    # Bottom accent line on heading
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:bottom w:val="single" w:sz="8" w:space="2" w:color="14305C"/>'
        f'</w:pBdr>'
    )
    p._p.get_or_add_pPr().append(pBdr)
    return p


def add_subheading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(36, 76, 136)
    return p


def add_body(doc, text, bold_prefix=None, space_after=5):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Calibri"
        rb.font.size = Pt(10)
        rb.font.color.rgb = DARK_TEXT
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.color.rgb = DARK_TEXT
    return p


def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.12
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Calibri"
        rb.font.size = Pt(9.8)
        rb.font.color.rgb = DARK_TEXT
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(9.8)
    r.font.color.rgb = DARK_TEXT
    return p


def add_code_block(doc, title, code_text):
    add_subheading(doc, title)
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.7)
    set_cell_shading(cell, "F8FAFC")
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    set_table_borders(tbl, "CBD5E1")
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(code_text)
    r.font.name = "Consolas"
    r.font.size = Pt(8.3)
    r.font.color.rgb = RGBColor(30, 41, 59)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_styled_table(doc, headers, rows, col_widths=None, status_col=None):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, "CBD5E1")

    # Header row
    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for idx, h in enumerate(headers):
        cell = hdr_row.cells[idx]
        if col_widths:
            cell.width = Inches(col_widths[idx])
        set_cell_shading(cell, "14305C")
        set_cell_margins(cell, top=90, bottom=90, left=85, right=85)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (idx == 0 or idx == status_col) else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(8.8)
        r.font.color.rgb = RGBColor(255, 255, 255)

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = tbl.rows[r_idx + 1]
        # Prevent row split across pages
        r_trPr = row._tr.get_or_add_trPr()
        r_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            if col_widths:
                cell.width = Inches(col_widths[c_idx])
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=70, bottom=70, left=85, right=85)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            if c_idx == status_col:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(8.4)
            if c_idx == 0:
                r.bold = True
                r.font.color.rgb = NAVY
            elif c_idx == status_col:
                r.bold = True
                if val == "PASS":
                    r.font.color.rgb = PASS_GREEN
                elif val in ("NOT EXECUTED", "PENDING"):
                    r.font.color.rgb = WARN_AMBER
                else:
                    r.font.color.rgb = RGBColor(180, 30, 30)
            else:
                r.font.color.rgb = DARK_TEXT

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    return tbl


def build_docx():
    doc = docx.Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

        header = section.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hp.add_run("Practical 11: Unit, Integration & White Box Testing | Digital Exam Management System")
        hr.font.name = "Calibri"
        hr.font.size = Pt(8.5)
        hr.font.color.rgb = MUTED_TEXT

        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fr = fp.add_run("Software Engineering Laboratory — Practical 11 Submission Report")
        fr.font.name = "Calibri"
        fr.font.size = Pt(8.5)
        fr.font.color.rgb = MUTED_TEXT

    # Title Block
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_before = Pt(4)
    title_p.paragraph_format.space_after = Pt(2)
    tr = title_p.add_run("PRACTICAL 11")
    tr.bold = True
    tr.font.name = "Calibri"
    tr.font.size = Pt(12)
    tr.font.color.rgb = RGBColor(36, 76, 136)

    main_t = doc.add_paragraph()
    main_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    main_t.paragraph_format.space_after = Pt(4)
    mr = main_t.add_run("Unit, Integration and White Box Testing")
    mr.bold = True
    mr.font.name = "Calibri"
    mr.font.size = Pt(20)
    mr.font.color.rgb = NAVY

    sub_t = doc.add_paragraph()
    sub_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_t.paragraph_format.space_after = Pt(12)
    sr = sub_t.add_run("Module Under Test: Login / Authentication Module — Digital Exam Management System")
    sr.italic = True
    sr.font.name = "Calibri"
    sr.font.size = Pt(11)
    sr.font.color.rgb = MUTED_TEXT

    # Summary Banner Table (Sections 1-4 quick card)
    add_styled_table(
        doc,
        ["Attribute", "Details"],
        [
            ("1. Practical Number and Title", "Practical 11 — Unit, Integration and White Box Testing"),
            ("2. Aim", "To inspect the existing Login / Authentication module and design, execute, and verify Unit, Integration, and White Box test cases comparing expected vs. actual outputs."),
            ("3. Project Name", "Digital Exam Management System (ExamiQ)"),
            ("4. Module Name", "Login / Authentication Module (JWT-based Stateless Authentication & Role-Based Access Control)"),
        ],
        col_widths=[2.1, 4.9],
    )

    # Section 5
    add_heading(doc, "5. Module Description")
    add_body(
        doc,
        "The Login / Authentication Module secures access to the Digital Exam Management System across three roles "
        "(STUDENT, FACULTY, ADMIN). On the frontend, Login.jsx validates non-empty credentials and invokes "
        "AuthContext.login(email, password), which calls POST /api/auth/login via Axios (api.js), persists the returned "
        "JWT (exam_token) and user profile (exam_user) in localStorage, and routes the user to their role-specific dashboard. "
        "On the backend, AuthController delegates to AuthService.login(LoginRequest), which authenticates credentials via "
        "Spring Security's AuthenticationManager (backed by CustomUserDetailsService and BCryptPasswordEncoder), verifies that "
        "the account is active, and issues an HS256-signed JWT through JwtUtil. Subsequent requests pass through JwtAuthFilter, "
        "which extracts and validates the Bearer token and populates SecurityContextHolder for role enforcement in SecurityConfig."
    )

    # Section 6
    add_heading(doc, "6. Tools and Technologies Used")
    add_styled_table(
        doc,
        ["Layer / Purpose", "Tool / Technology", "Version / Details"],
        [
            ("Backend Framework", "Spring Boot & Spring Security", "Spring Boot 3.3.4, Java 22 (JDK 22.0.1, target release 21)"),
            ("Build & Test Runner", "Apache Maven & Surefire", "Maven 3.9.6 (cached wrapper), maven-surefire-plugin 3.2.5"),
            ("Unit & White Box Frameworks", "JUnit 5 (Jupiter) & Mockito", "Provided by spring-boot-starter-test + MockitoExtension"),
            ("Validation Testing", "Jakarta Bean Validation", "spring-boot-starter-validation (Hibernate Validator)"),
            ("Integration Testing", "SpringBootTest + MockMvc + H2", "In-memory H2 (jdbc:h2:mem:testexamdb;MODE=MySQL) via profile 'test'"),
            ("JWT Library", "JJWT (io.jsonwebtoken)", "0.11.5 (jjwt-api, jjwt-impl, jjwt-jackson)"),
            ("Frontend Stack", "React 19 + Vite + Axios", "react 19.3.1, vite 8.3.4, axios 1.20.0 (no JS test runner installed)"),
            ("Code Coverage Tool", "JaCoCo (Inspection Result)", "Not configured in backend/pom.xml (numeric % NOT MEASURED)"),
        ],
        col_widths=[1.8, 2.1, 3.1],
    )

    # Section 7
    add_heading(doc, "7. Existing Source Code References")
    add_styled_table(
        doc,
        ["Component", "Source File Path", "Inspected Methods / Responsibilities"],
        [
            ("Auth Controller", "backend/src/main/java/com/exam/controller/AuthController.java", "login(@Valid LoginRequest), register(@Valid RegisterRequest)"),
            ("Auth Service", "backend/src/main/java/com/exam/service/AuthService.java", "login(LoginRequest), register(RegisterRequest)"),
            ("User Details Service", "backend/src/main/java/com/exam/security/CustomUserDetailsService.java", "loadUserByUsername(String email)"),
            ("JWT Utility", "backend/src/main/java/com/exam/security/JwtUtil.java", "generateToken(...), extractEmail(...), validateToken(...)"),
            ("JWT Filter", "backend/src/main/java/com/exam/security/JwtAuthFilter.java", "doFilterInternal(HttpServletRequest, HttpServletResponse, FilterChain)"),
            ("Security Config", "backend/src/main/java/com/exam/config/SecurityConfig.java", "securityFilterChain(...), passwordEncoder(), authenticationManager(...)"),
            ("Exception Handler", "backend/src/main/java/com/exam/exception/GlobalExceptionHandler.java", "handleBadCredentials, handleDisabled, handleValidationErrors"),
            ("DTOs & Entity", "backend/src/main/java/com/exam/dto/LoginRequest.java, entity/User.java", "@NotBlank/@Email rules; active flag, Role enum, unique email"),
            ("Frontend Login Flow", "frontend/src/pages/Login.jsx, context/AuthContext.jsx, services/api.js", "handleLogin, login(), authService.login, Axios Bearer interceptor"),
        ],
        col_widths=[1.3, 3.1, 2.6],
    )

    add_code_block(
        doc,
        "Excerpt 1: AuthService.login & AuthService.register (com/exam/service/AuthService.java)",
        "public AuthResponse register(RegisterRequest request) {\n"
        "    if (request.getConfirmPassword() != null && !request.getConfirmPassword().isBlank()) {\n"
        "        if (!request.getPassword().equals(request.getConfirmPassword())) {\n"
        "            throw new IllegalArgumentException(\"Passwords do not match\");\n"
        "        }\n"
        "    }\n"
        "    if (userRepository.existsByEmail(request.getEmail())) {\n"
        "        throw new IllegalArgumentException(\"Email is already registered\");\n"
        "    }\n"
        "    ...\n"
        "}\n\n"
        "public AuthResponse login(LoginRequest request) {\n"
        "    authenticationManager.authenticate(\n"
        "        new UsernamePasswordAuthenticationToken(request.getEmail(), request.getPassword()));\n"
        "    User user = userRepository.findByEmail(request.getEmail())\n"
        "        .orElseThrow(() -> new IllegalArgumentException(\"User not found\"));\n"
        "    if (!user.isActive()) {\n"
        "        throw new IllegalStateException(\"Account is disabled\");\n"
        "    }\n"
        "    String token = jwtUtil.generateToken(user.getEmail(), user.getRole().name(), user.getId());\n"
        "    return new AuthResponse(token, user.getId(), user.getName(), user.getEmail(), user.getRole().name());\n"
        "}"
    )

    add_code_block(
        doc,
        "Excerpt 2: JwtAuthFilter.doFilterInternal (com/exam/security/JwtAuthFilter.java)",
        "final String authHeader = request.getHeader(\"Authorization\");\n"
        "if (authHeader == null || !authHeader.startsWith(\"Bearer \")) {\n"
        "    filterChain.doFilter(request, response);\n"
        "    return;\n"
        "}\n"
        "try {\n"
        "    String token = authHeader.substring(7);\n"
        "    String email = jwtUtil.extractEmail(token);\n"
        "    if (email != null && SecurityContextHolder.getContext().getAuthentication() == null) {\n"
        "        UserDetails userDetails = userDetailsService.loadUserByUsername(email);\n"
        "        if (jwtUtil.validateToken(token, userDetails)) {\n"
        "            // populate SecurityContextHolder\n"
        "        }\n"
        "    }\n"
        "} catch (Exception e) {\n"
        "    logger.error(\"JWT authentication error: \" + e.getMessage());\n"
        "}\n"
        "filterChain.doFilter(request, response);"
    )

    # Section 8
    add_heading(doc, "8. Unit Testing")
    add_body(
        doc,
        "Ten isolated unit tests (UT01-UT10) were implemented in AuthServiceUnitTest.java (7 tests) and "
        "SecurityAuthUnitTest.java (3 tests) using JUnit 5, Mockito, and Jakarta Bean Validation. All dependencies "
        "(UserRepository, PasswordEncoder, AuthenticationManager, JwtUtil) were mocked where appropriate so each "
        "unit's logic was verified in isolation without database or web server startup."
    )
    add_styled_table(
        doc,
        ["Test ID", "Function", "Input", "Expected Output", "Actual Output", "Status"],
        [
            ("UT01", "AuthService.login", "Valid email & password for active mocked STUDENT", "AuthResponse with id 101, role STUDENT, non-null token", "Returned AuthResponse matching id, email, role & token", "PASS"),
            ("UT02", "AuthService.login", "Valid email + wrong password (BadCredentialsException)", "Throws BadCredentialsException; repo/JWT not called", "Threw BadCredentialsException; 0 repo/JWT calls", "PASS"),
            ("UT03", "AuthService.login", "Non-existing email (findByEmail returns empty)", "Throws IllegalArgumentException(\"User not found\")", "Threw IllegalArgumentException(\"User not found\")", "PASS"),
            ("UT04", "AuthService.login", "Disabled user (user.isActive() == false)", "Throws IllegalStateException(\"Account is disabled\")", "Threw IllegalStateException(\"Account is disabled\")", "PASS"),
            ("UT05", "AuthService.login", "Null LoginRequest object", "Throws NullPointerException; no mock interactions", "Threw NullPointerException; zero interactions", "PASS"),
            ("UT06", "LoginRequest validation", "Empty email (\"\") and empty password (\"\")", "2 @NotBlank violations for email & password", "2 violations: Email is required; Password is required", "PASS"),
            ("UT07", "LoginRequest validation", "Malformed email (\"invalid-email-format\")", "1 @Email violation on email property", "1 violation: Invalid email format", "PASS"),
            ("UT08", "CustomUserDetailsService.loadUserByUsername", "Existing active student email", "UserDetails with ROLE_STUDENT, enabled=true", "Returned UserDetails with ROLE_STUDENT & enabled=true", "PASS"),
            ("UT09", "CustomUserDetailsService.loadUserByUsername", "Unknown email (\"unknown@test.local\")", "Throws UsernameNotFoundException", "Threw UsernameNotFoundException with exact message", "PASS"),
            ("UT10", "JwtUtil.generateToken & validateToken", "email, role=\"FACULTY\", userId=55L", "3-part JWT; claims match; validateToken=true", "3-part JWT; extracted email/FACULTY/55; valid=true", "PASS"),
        ],
        col_widths=[0.6, 1.35, 1.45, 1.45, 1.45, 0.7],
        status_col=5,
    )

    # Section 9
    add_heading(doc, "9. Integration Testing")
    add_body(
        doc,
        "Six Spring Boot integration tests (IT01-IT06) were executed in AuthIntegrationTest.java using @SpringBootTest, "
        "@AutoConfigureMockMvc, and @ActiveProfiles(\"test\") against an isolated in-memory H2 database (mem:testexamdb). "
        "Isolated test accounts (qa.integration.student@test.local and qa.integration.disabled@test.local) were seeded in "
        "@BeforeEach and deleted in @AfterEach. Frontend React UI execution (IT07) is reported honestly as NOT EXECUTED "
        "because frontend/package.json has no JS test runner (Vitest/Jest) installed."
    )
    add_styled_table(
        doc,
        ["Test ID", "Components Tested", "Scenario", "Expected Output", "Actual Output", "Status"],
        [
            ("IT01", "AuthController + AuthService + UserRepository + PasswordEncoder + JwtUtil", "POST /api/auth/login with valid isolated test user", "200 OK; JSON id, name, email, role=STUDENT, 3-part JWT", "200 OK; matched user JSON and 3-part JWT", "PASS"),
            ("IT02", "AuthController + AuthenticationManager + GlobalExceptionHandler", "POST /api/auth/login with wrong password", "401 Unauthorized; message=\"Invalid email or password\"", "401 Unauthorized; exact error JSON returned", "PASS"),
            ("IT03", "AuthController + CustomUserDetailsService + GlobalExceptionHandler", "POST /api/auth/login with non-existing email", "401 Unauthorized; message=\"Invalid email or password\"", "401 Unauthorized; exact error JSON returned", "PASS"),
            ("IT04", "AuthController + CustomUserDetailsService + GlobalExceptionHandler", "POST /api/auth/login for disabled user (active=false)", "403 Forbidden; message=\"Account is disabled\"", "403 Forbidden; exact error JSON returned", "PASS"),
            ("IT05", "AuthController + @Valid LoginRequest + GlobalExceptionHandler", "POST /api/auth/login with empty email & password", "400 Bad Request; Validation failed + field errors", "400 Bad Request; email & password errors matched", "PASS"),
            ("IT06", "Login JWT + JwtAuthFilter + SecurityConfig + Protected Controllers", "Use login JWT on /api/student/profile and /api/admin/dashboard", "200 OK on student profile; 403 Forbidden on admin", "200 OK on student profile; 403 Forbidden on admin", "PASS"),
            ("IT07", "Frontend Login.jsx + AuthContext.jsx + api.js + Backend API", "Execute automated React component login & redirect test", "Verify form, API call, localStorage, role redirect", "Backend contract verified (IT01/IT06); UI test NOT EXECUTED (no Vitest/Jest)", "NOT EXECUTED"),
        ],
        col_widths=[0.58, 1.45, 1.35, 1.35, 1.47, 0.8],
        status_col=5,
    )

    # Section 10
    add_heading(doc, "10. White Box Testing")
    add_body(
        doc,
        "Fourteen white box test cases (WB01-WB14) were designed in AuthWhiteBoxTest.java by inspecting the exact "
        "control-flow branches, compound boolean short-circuits, null checks, and try/catch blocks in AuthService.register, "
        "AuthService.login, JwtAuthFilter.doFilterInternal, and JwtUtil.validateToken."
    )
    add_styled_table(
        doc,
        ["Test ID", "Branch Tested", "Input Condition", "Expected Output", "Actual Output", "Status"],
        [
            ("WB01", "AuthService.register: outer IF false, dup IF false", "confirmPassword=null, unique email", "Skips match check, saves STUDENT user", "Saved STUDENT user, returned token", "PASS"),
            ("WB02", "AuthService.register: outer IF true, inner IF true", "Non-blank mismatched confirmPassword", "Throws IllegalArgumentException(\"Passwords do not match\")", "Threw expected exception; skipped repo", "PASS"),
            ("WB03", "AuthService.register: inner IF false, dup IF true", "Matching confirmPassword, existing email", "Throws IllegalArgumentException(\"Email is already registered\")", "Threw expected exception; save skipped", "PASS"),
            ("WB04", "AuthService.register: short-circuit !isBlank() false", "confirmPassword=\"   \", unique email", "Skips mismatch check, saves user", "Saved user id 4, returned token", "PASS"),
            ("WB05", "AuthService.login: findByEmail.orElseThrow branch", "Repository returns Optional.empty()", "Throws IllegalArgumentException(\"User not found\")", "Threw IllegalArgumentException", "PASS"),
            ("WB06", "AuthService.login: if (!user.isActive()) TRUE", "Mocked auth passes, user.active=false", "Throws IllegalStateException(\"Account is disabled\")", "Threw IllegalStateException", "PASS"),
            ("WB07", "AuthService.login: if (!user.isActive()) FALSE", "Mocked auth passes, user.active=true", "Generates JWT & returns AuthResponse", "Returned AuthResponse (ADMIN)", "PASS"),
            ("WB08", "JwtAuthFilter: authHeader == null early return", "Missing Authorization header", "Continues filterChain; SecurityContext null", "SecurityContext null; chain continued", "PASS"),
            ("WB09", "JwtAuthFilter: !startsWith(\"Bearer \") early return", "Authorization: Basic ...", "Continues filterChain without JWT parsing", "SecurityContext null; 0 jwtUtil calls", "PASS"),
            ("WB10", "JwtAuthFilter: valid Bearer & validateToken TRUE", "Valid Bearer token + matching UserDetails", "Populates SecurityContextHolder", "Authentication set for wb10@test.local", "PASS"),
            ("WB11", "JwtAuthFilter: validateToken FALSE branch", "Bearer token fails validateToken", "Skips SecurityContext, continues chain", "SecurityContext null; chain continued", "PASS"),
            ("WB12", "JwtAuthFilter: catch(Exception e) block", "extractEmail throws RuntimeException", "Logs error, keeps context null, continues chain", "Logged error; context null; chain continued", "PASS"),
            ("WB13", "JwtUtil.validateToken: username mismatch (&& left false)", "Token subject != UserDetails username", "Returns false", "Returned false", "PASS"),
            ("WB14", "JwtUtil.validateToken: expired token condition", "Token generated with expiration=-1000ms", "Throws ExpiredJwtException in JJWT parser", "Threw ExpiredJwtException", "PASS"),
        ],
        col_widths=[0.58, 1.5, 1.35, 1.45, 1.42, 0.7],
        status_col=5,
    )

    add_subheading(doc, "Branch Coverage Assessment & Tooling Note")
    add_body(
        doc,
        "JaCoCo is NOT configured in backend/pom.xml, so automated bytecode branch coverage percentages are NOT MEASURED. "
        "By static branch inspection, all targeted decision outcomes in AuthService.register (4/4), AuthService.login (3/3), "
        "JwtAuthFilter.doFilterInternal (5/5 inspected outcomes), and JwtUtil.validateToken (3/3 across UT10/WB13/WB14) were "
        "exercised. Minimum setup to generate JaCoCo reports: add org.jacoco:jacoco-maven-plugin (0.8.12) to backend/pom.xml "
        "with prepare-agent and report goals, then run mvn test jacoco:report."
    )

    # Section 11
    add_heading(doc, "11. Expected vs Actual Results")
    add_body(
        doc,
        "All 30 backend test cases executed via Maven Surefire (10 Unit, 6 Integration, 14 White Box) matched their expected "
        "outputs with 0 failures, 0 errors, and 0 skipped tests. One notable white-box observation confirmed during inspection "
        "and testing: when a disabled user logs in through the full Spring Security pipeline (IT04), DaoAuthenticationProvider "
        "throws DisabledException (HTTP 403 via GlobalExceptionHandler) before AuthService.login reaches line 63; however, when "
        "AuthenticationManager is mocked in unit/white-box testing (UT04/WB06), line 63 of AuthService.login directly catches "
        "!user.isActive() and throws IllegalStateException(\"Account is disabled\")."
    )

    # Section 12
    add_heading(doc, "12. Screenshot Evidence Checklist")
    add_styled_table(
        doc,
        ["#", "Required Screenshot", "Exact Capture Instructions (IDE / Terminal / Browser)"],
        [
            ("1", "Project folder structure", "Expand project_SE in IDE showing backend/src/main/java/com/exam, backend/src/test/java/com/exam, and frontend/src."),
            ("2", "Authentication source code & selected methods", "Open AuthService.java (login, register) and AuthController.java (login) side-by-side in IDE."),
            ("3", "Unit test execution results", "Capture IDE Test Runner or terminal output showing AuthServiceUnitTest (7/7) and SecurityAuthUnitTest (3/3) passing, plus total 30/30 BUILD SUCCESS."),
            ("4", "Successful integration test / API response", "Capture AuthIntegrationTest IT01 passing or Postman POST /api/auth/login returning 200 OK (mask raw token before sharing)."),
            ("5", "Failed login integration test / API response", "Capture IT02/IT03/IT04 passing or Postman POST /api/auth/login with wrong password returning 401 Unauthorized."),
            ("6", "Successful frontend login / dashboard", "Open http://localhost:5173/login in browser, sign in, and capture the redirected dashboard (/student/dashboard or /admin/dashboard)."),
            ("7", "Conditional statements for white box testing", "Open AuthService.java (lines 32-40, 60-65) and JwtAuthFilter.java (lines 34-58) highlighting the branch conditions."),
            ("8", "Branch coverage report (if configured)", "Note JaCoCo is not configured in pom.xml, or capture target/site/jacoco/index.html after adding jacoco-maven-plugin."),
        ],
        col_widths=[0.4, 2.2, 4.4],
    )

    # Section 13
    add_heading(doc, "13. Problems Encountered")
    add_bullet(doc, "mvn was not available on the global Windows PATH; resolved by invoking the cached Maven 3.9.6 wrapper distribution located under %USERPROFILE%\\.m2\\wrapper\\dists\\.", bold_prefix="Maven CLI Path: ")
    add_bullet(doc, "PowerShell split unquoted -Dstyle.color=never into an unknown lifecycle phase; resolved by running mvn.cmd test -B (batch mode).", bold_prefix="PowerShell Flag Parsing: ")
    add_bullet(doc, "backend/pom.xml does not configure JaCoCo, and frontend/package.json has no JS test runner (Vitest/Jest), preventing automated numeric coverage % and browser UI test execution without modifying project dependencies.", bold_prefix="Missing Coverage & Frontend Runners: ")

    # Section 14
    add_heading(doc, "14. Final Result")
    add_styled_table(
        doc,
        ["Category", "Executed", "Passed", "Failed / Errors", "Not Executed", "Outcome"],
        [
            ("Unit Tests (UT01-UT10)", "10", "10", "0", "0", "PASS"),
            ("Integration Tests (IT01-IT06)", "6", "6", "0", "0", "PASS"),
            ("Frontend UI Integration (IT07)", "0", "0", "0", "1", "NOT EXECUTED"),
            ("White Box Tests (WB01-WB14)", "14", "14", "0", "0", "PASS"),
            ("Total Executed Backend Suite", "30", "30", "0", "1 (Frontend UI)", "PASS"),
        ],
        col_widths=[2.1, 0.85, 0.85, 1.0, 1.0, 1.2],
        status_col=5,
    )

    # Section 15
    add_heading(doc, "15. Conclusion")
    add_body(
        doc,
        "Practical 11 successfully verified the Login / Authentication Module of the Digital Exam Management System across "
        "unit, integration, and white box testing levels without modifying any production code. Thirty automated backend "
        "tests ran cleanly in an isolated test profile (30 passed, 0 failed in 17.283 s of Surefire execution; 28.187 s total "
        "Maven build), validating DTO constraints, BCrypt + AuthenticationManager authentication, HS256 JWT generation and "
        "filter enforcement, role-based access control, and exception mapping. To achieve full automated coverage reporting "
        "and frontend UI regression testing in future sprints, adding jacoco-maven-plugin to backend/pom.xml and Vitest with "
        "React Testing Library to frontend/package.json is recommended."
    )

    out_path = Path(r"c:\Users\mridu\web development\project_SE\reports\Practical_11_Unit_Integration_WhiteBox_Testing.docx")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    print(f"DOCX generated successfully: {out_path}")


if __name__ == "__main__":
    build_docx()
