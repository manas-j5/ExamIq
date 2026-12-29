import json
from pathlib import Path
from fpdf import FPDF

class PDFReport(FPDF):
    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(100, 100, 100)
            self.cell(0, 8, "Software Metrics & Complexity Analysis -- Digital Exam Management System", border=0, align="L")
            self.cell(0, 8, f"Page {self.page_no()}", border=0, align="R", new_x="LMARGIN", new_y="NEXT")
            self.set_draw_color(200, 200, 200)
            self.line(10, 15, 200, 15)
            self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, "Academic Session 10 Deliverable | Confidential & Evaluative", align="C")

def build_pdf():
    pdf = PDFReport()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # Title Banner
    pdf.set_fill_color(24, 43, 73) # Navy
    pdf.rect(0, 0, 210, 42, 'F')
    
    pdf.set_y(10)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 10, "Software Metrics & Complexity Analysis", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(210, 225, 245)
    pdf.cell(0, 8, "Digital Exam Management System (Academic Session 10)", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(18)

    # Metadata Card
    pdf.set_text_color(30, 30, 30)
    pdf.set_fill_color(245, 247, 250)
    pdf.set_draw_color(210, 215, 225)
    pdf.rect(10, 48, 190, 24, 'DF')
    
    pdf.set_y(50)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(45, 6, "  Target System:", border=0)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(50, 6, "Digital Exam Management System", border=0)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(45, 6, "Analysis Date:", border=0)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(50, 6, "November 2026", border=0, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(45, 6, "  Backend Stack:", border=0)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(50, 6, "Spring Boot 3.3.4, Java 22, MySQL", border=0)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(45, 6, "Frontend Stack:", border=0)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(50, 6, "React 19, Vite, JS/CSS", border=0, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(45, 6, "  Scope Exclusions:", border=0)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(145, 6, "node_modules, target, build, dist, .git, bin (Zero mock/invented data)", border=0, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(10)

    def section_heading(title):
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(18, 52, 102)
        pdf.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(18, 52, 102)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(4)

    # 1. Project Overview & Methodology
    section_heading("1. Project Overview & Measurement Methodology")
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(40, 40, 40)
    overview_text = (
        "This deliverable provides comprehensive static code metrics collected directly from actual repository source files "
        "of the Digital Exam Management System. Analysis was executed strictly across backend Java files and frontend "
        "React/JavaScript/CSS files. All build artifacts, external libraries, and generated folders were strictly omitted. "
        "Measurement rules follow IEEE/ISO static analysis practices, standard Halstead software science formulas, "
        "IFPUG Function Point Analysis (v4.3), and McCabe Cyclomatic Complexity."
    )
    pdf.multi_cell(190, 5, overview_text)
    pdf.ln(3)

    # 2. Size-Oriented Metrics (LOC)
    section_heading("2. Size-Oriented Metrics (Lines of Code)")
    pdf.set_font("Helvetica", "", 8.5)
    pdf.multi_cell(190, 4.5, "Counting Rules: Blank = whitespace only. Comment = lines with //, /*, *, /**. Code = executable source statements. Total = Blank + Comment + Code.")
    pdf.ln(2)

    # Table Header
    pdf.set_fill_color(33, 63, 110)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.cell(45, 6, "Source Category", 1, 0, "C", True)
    pdf.cell(25, 6, "Files", 1, 0, "C", True)
    pdf.cell(30, 6, "Blank Lines", 1, 0, "C", True)
    pdf.cell(30, 6, "Comment Lines", 1, 0, "C", True)
    pdf.cell(30, 6, "Code (SLOC)", 1, 0, "C", True)
    pdf.cell(30, 6, "Total LOC", 1, 1, "C", True)

    rows_loc = [
        ("Backend Java (.java)", "53", "554", "47", "2,746", "3,347"),
        ("Frontend JS/JSX (.js, .jsx)", "32", "461", "28", "5,536", "6,025"),
        ("Frontend Stylesheet (.css)", "2", "81", "12", "476", "569"),
        ("Frontend Subtotal", "34", "542", "40", "6,012", "6,594"),
        ("Entire Project Total", "87", "1,096", "87", "8,758", "9,941"),
    ]
    for row in rows_loc:
        is_total = "Total" in row[0]
        if is_total:
            pdf.set_fill_color(230, 238, 250)
            pdf.set_font("Helvetica", "B", 8.5)
            pdf.set_text_color(15, 30, 70)
        else:
            pdf.set_fill_color(255, 255, 255)
            pdf.set_font("Helvetica", "", 8.5)
            pdf.set_text_color(40, 40, 40)
        pdf.cell(45, 5.5, row[0], 1, 0, "L", is_total)
        pdf.cell(25, 5.5, row[1], 1, 0, "C", is_total)
        pdf.cell(30, 5.5, row[2], 1, 0, "R", is_total)
        pdf.cell(30, 5.5, row[3], 1, 0, "R", is_total)
        pdf.cell(30, 5.5, row[4], 1, 0, "R", is_total)
        pdf.cell(30, 5.5, row[5], 1, 1, "R", is_total)

    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 5, "Total KLOC = 9.941 KLOC | Code-Only KSLOC = 8.758 KSLOC", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # 3. Halstead Software Science Metrics
    section_heading("3. Halstead Complexity Metrics")
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(40, 40, 40)
    pdf.multi_cell(190, 4.5, "Language-aware lexical tokenization separating distinct/total operators (n1, N1) and operands (n2, N2). Formulas: n = n1 + n2; N = N1 + N2; V = N * log2(n); D = (n1/2) * (N2/n2); E = D * V; T = E/18 s; B = V/3000.")
    pdf.ln(2)

    # Table Header
    pdf.set_fill_color(33, 63, 110)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(50, 5.5, "Metric Parameter", 1, 0, "L", True)
    pdf.cell(45, 5.5, "Java Backend", 1, 0, "C", True)
    pdf.cell(45, 5.5, "JavaScript / JSX Frontend", 1, 0, "C", True)
    pdf.cell(50, 5.5, "Combined Interpretation", 1, 1, "C", True)

    halstead_rows = [
        ("Distinct Operators (n1)", "55", "56", "Upper bound (shared syntax)"),
        ("Distinct Operands (n2)", "1,135", "1,209", "Lexical identifier space"),
        ("Total Operators (N1)", "13,557", "24,050", "37,607 (additive total)"),
        ("Total Operands (N2)", "9,698", "14,123", "23,821 (additive total)"),
        ("Program Vocabulary (n)", "1,190", "1,265", "Token variety per subsystem"),
        ("Program Length (N)", "23,255", "38,173", "61,428 (additive total)"),
        ("Volume (V) [bits]", "237,590.42", "393,369.77", "High cognitive information capacity"),
        ("Difficulty (D)", "234.97", "327.08", "Frontend component logic redundancy"),
        ("Effort (E) [mental discrim.]", "55,827,469.94", "128,664,778.55", "184.49 x 10^6 combined effort"),
        ("Time Required (T) [hours]", "861.54 hrs (~5.3 mo)", "1,985.57 hrs (~12.4 mo)", "2,847.11 developer hours (~17.7 mo)"),
        ("Delivered Bugs Estimate (B)", "79.20 bugs", "131.12 bugs", "210.32 projected latent faults"),
    ]

    for item in halstead_rows:
        pdf.set_fill_color(255, 255, 255)
        pdf.set_text_color(40, 40, 40)
        pdf.set_font("Helvetica", "", 7.8)
        pdf.cell(50, 5, item[0], 1, 0, "L")
        pdf.cell(45, 5, item[1], 1, 0, "C")
        pdf.cell(45, 5, item[2], 1, 0, "C")
        pdf.cell(50, 5, item[3], 1, 1, "L")

    pdf.ln(5)

    # 4. Function Point Analysis (IFPUG)
    pdf.add_page()
    section_heading("4. Function Point Analysis (IFPUG FPA v4.3)")
    pdf.set_font("Helvetica", "", 8.5)
    pdf.multi_cell(190, 4.5, "Based on actual endpoints (49 REST endpoints), entities (12), DTOs (10), and user interface transactional boundaries. Weights follow IFPUG Average complexity standards.")
    pdf.ln(2)

    # FP Table
    pdf.set_fill_color(33, 63, 110)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(45, 5.5, "Component Function Type", 1, 0, "L", True)
    pdf.cell(85, 5.5, "Actual Repository Mapping Examples", 1, 0, "L", True)
    pdf.cell(20, 5.5, "Count", 1, 0, "C", True)
    pdf.cell(20, 5.5, "Weight", 1, 0, "C", True)
    pdf.cell(20, 5.5, "UFP", 1, 1, "C", True)

    fp_rows = [
        ("External Inputs (EI)", "login, register, saveAnswer, createExam, addQuestion, updateProfile", "18", "4 (Avg)", "72"),
        ("External Outputs (EO)", "calculateAndSaveResult, examAnalytics, violationReport, statsSummary", "14", "5 (Avg)", "70"),
        ("External Inquiries (EQ)", "getAvailableExams, getAttemptStatus, getQuestions, getSystemOverview", "22", "4 (Avg)", "88"),
        ("Internal Logical Files (ILF)", "User, Exam, ExamAttempt, Question, Answer, Result, Violation, Course...", "10", "10 (Avg)", "100"),
        ("External Interface Files (EIF)", "None identified (Self-contained JWT auth; no third-party APIs/webhooks)", "0", "7 (Avg)", "0"),
    ]

    for r in fp_rows:
        pdf.set_fill_color(255, 255, 255)
        pdf.set_text_color(40, 40, 40)
        pdf.set_font("Helvetica", "", 7.5)
        pdf.cell(45, 5, r[0], 1, 0, "L")
        pdf.cell(85, 5, r[1], 1, 0, "L")
        pdf.cell(20, 5, r[2], 1, 0, "C")
        pdf.cell(20, 5, r[3], 1, 0, "C")
        pdf.cell(20, 5, r[4], 1, 1, "R")

    pdf.set_fill_color(230, 238, 250)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(15, 30, 70)
    pdf.cell(170, 5.5, "Unadjusted Function Points (UFP) Total", 1, 0, "R", True)
    pdf.cell(20, 5.5, "330 UFP", 1, 1, "R", True)
    pdf.ln(2)

    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(80, 80, 80)
    pdf.multi_cell(190, 4, "Note on Adjusted Function Points (AFP): General System Characteristics (14 GSCs such as distributed data, performance, online update, installation ease) require production environment telemetry not accessible via static analysis. Per measurement rigor, AFP is reported as NOT MEASURED rather than assuming arbitrary adjustment factors.")
    pdf.ln(4)

    # 5. Cyclomatic Complexity
    section_heading("5. Cyclomatic Complexity (McCabe CC)")
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(40, 40, 40)
    pdf.multi_cell(190, 4.5, "Evaluated across 172 backend methods across controllers, services, security filters, and configuration handlers using formula CC = Decision Points + 1 (verified with E - N + 2P). Average CC = 1.67, Maximum CC = 12.")
    pdf.ln(2)

    # CC Table
    pdf.set_fill_color(33, 63, 110)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(50, 5.5, "Method Name", 1, 0, "L", True)
    pdf.cell(70, 5.5, "Source File / Class", 1, 0, "L", True)
    pdf.cell(25, 5.5, "Complexity (CC)", 1, 0, "C", True)
    pdf.cell(45, 5.5, "Evaluation Category", 1, 1, "C", True)

    cc_rows = [
        ("startExam", "ExamAttemptService.java", "12", "High (Refactoring Target)"),
        ("calculateAndSaveResult", "ExamAttemptService.java", "9", "Moderate (Manageable)"),
        ("run (seeding demo data)", "DataInitializer.java", "7", "Moderate (Sequential logic)"),
        ("doFilterInternal", "JwtAuthFilter.java", "7", "Moderate (Filter pipeline)"),
        ("saveAnswer", "ExamAttemptService.java", "6", "Moderate (Validation branches)"),
        ("updateExam", "ExamService.java", "6", "Moderate (State transition)"),
        ("register", "AuthService.java", "5", "Low (Simple Guard Clauses)"),
        ("createExam", "ExamService.java", "5", "Low (Entity Builder)"),
        ("publishExam", "ExamService.java", "5", "Low (State Machine)"),
        ("submitExam", "ExamAttemptService.java", "3", "Low (Delegation Method)"),
        ("login", "AuthService.java", "2", "Low (Auth & Token gen)"),
        ("getResult", "ResultService.java", "2", "Low (DTO Aggregation)"),
    ]

    for row in cc_rows:
        pdf.set_fill_color(255, 255, 255)
        pdf.set_text_color(40, 40, 40)
        pdf.set_font("Helvetica", "", 7.5)
        pdf.cell(50, 4.8, row[0], 1, 0, "L")
        pdf.cell(70, 4.8, row[1], 1, 0, "L")
        pdf.cell(25, 4.8, row[2], 1, 0, "C")
        pdf.cell(45, 4.8, row[3], 1, 1, "L")

    pdf.ln(5)

    # 6. Control Flow Graphs (CFG)
    pdf.add_page()
    section_heading("6. Control Flow Graph (CFG) Analysis of Key Core Methods")
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(40, 40, 40)
    pdf.multi_cell(190, 4.5, "Rigorous graph-theoretic derivation matching actual method source code. Nodes (N) represent statement blocks; Edges (E) represent directional control transfer. Formulas: CC = E - N + 2P (with P = 1).")
    pdf.ln(3)

    # Box 1: AuthService.login
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(180, 195, 215)
    pdf.rect(10, pdf.get_y(), 190, 52, 'DF')
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(20, 50, 100)
    pdf.cell(0, 6, "Method 1: AuthService.login(LoginRequest request) [com/exam/service/AuthService.java]", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(40, 40, 40)
    cfg1 = (
        "  - Entry Node (1): Call authenticationManager.authenticate(request credentials)\n"
        "  - Node (2): userRepository.findByEmail(request.getEmail()) (orElseThrow: Exception Branch -> Exit 7)\n"
        "  - Decision Node (3): Condition [!user.isActive()]\n"
        "  - Edge (3 -> 4) True: Throw IllegalStateException('Account is disabled') -> Exit (7)\n"
        "  - Edge (3 -> 5) False: Account active; invoke jwtUtil.generateToken(...)\n"
        "  - Node (6): Construct AuthResponse(token, ...) and return\n"
        "  - Exit Node (7): Terminal execution\n"
        "  * Graph Metrics: Nodes N = 7, Edges E = 7, Connected Components P = 1\n"
        "  * Cyclomatic Complexity CC = E - N + 2P = 7 - 7 + 2(1) = 2 (Verified: 1 decision + 1 = 2)"
    )
    pdf.multi_cell(190, 4.2, cfg1)
    pdf.ln(5)

    # Box 2: ExamAttemptService.submitExam
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(180, 195, 215)
    pdf.rect(10, pdf.get_y(), 190, 54, 'DF')
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(20, 50, 100)
    pdf.cell(0, 6, "Method 2: ExamAttemptService.submitExam(attemptId, studentId) [ExamAttemptService.java]", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(40, 40, 40)
    cfg2 = (
        "  - Entry Node (1): attemptRepository.findById(attemptId) (orElseThrow Exception -> Exit 8)\n"
        "  - Decision Node (2): Check Authorization [!attempt.getStudent().getId().equals(studentId)]\n"
        "  - Edge (2 -> 3) True: Throw IllegalArgumentException('Unauthorized') -> Exit (8)\n"
        "  - Decision Node (4): Check Submission State [attempt.isSubmitted()]\n"
        "  - Edge (4 -> 5) True: Throw IllegalStateException('Exam already submitted') -> Exit (8)\n"
        "  - Node (6): Set submitted=true, record submittedAt=now(), persist attemptRepository.save(attempt)\n"
        "  - Node (7): Delegate to calculateAndSaveResult(attempt) and return result map\n"
        "  - Exit Node (8): Final Return or Terminal Exception\n"
        "  * Graph Metrics: Nodes N = 8, Edges E = 9, Connected Components P = 1\n"
        "  * Cyclomatic Complexity CC = E - N + 2P = 9 - 8 + 2(1) = 3 (Verified: 2 decisions + 1 = 3)"
    )
    pdf.multi_cell(190, 4.2, cfg2)
    pdf.ln(5)

    # Box 3: ExamAttemptService.saveAnswer
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(180, 195, 215)
    pdf.rect(10, pdf.get_y(), 190, 65, 'DF')
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(20, 50, 100)
    pdf.cell(0, 6, "Method 3: ExamAttemptService.saveAnswer(attemptId, req, studentId) [ExamAttemptService.java]", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(40, 40, 40)
    cfg3 = (
        "  - Entry Node (1): Fetch ExamAttempt via ID (throws if missing -> Exit)\n"
        "  - Decision Node (2): Authorization check [!attempt.student == studentId] -> throws\n"
        "  - Decision Node (3): Submission check [attempt.isSubmitted()] -> throws\n"
        "  - Decision Node (4): Timer expired [endTime != null && now > endTime] -> calls submitExam() & returns\n"
        "  - Node (5): Query answerRepository.findByExamAttemptIdAndQuestionId(...)\n"
        "  - Decision Node (6): Answer existence check [existingAnswer.isPresent()]\n"
        "      * Edge (6 -> 7a) True: existingAnswer.get()\n"
        "      * Edge (6 -> 7b) False: Instantiate new Answer() and link foreign entities\n"
        "  - Node (8): Update selectedOption, update markedForReview, answerRepository.save(answer)\n"
        "  - Node (9): Construct response map and return to caller\n"
        "  - Exit Node (10): Terminal Exit\n"
        "  * Graph Metrics: Nodes N = 10, Edges E = 14, Connected Components P = 1\n"
        "  * Cyclomatic Complexity CC = E - N + 2P = 14 - 10 + 2(1) = 6 (Verified: 5 decisions + 1 = 6)"
    )
    pdf.multi_cell(190, 4.2, cfg3)
    pdf.ln(6)

    # 7. Key Findings & Conclusion
    pdf.add_page()
    section_heading("7. Key Findings & Architectural Observations")
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(40, 40, 40)
    findings = [
        "Balanced Architecture: The codebase contains 9,941 total lines (8,758 SLOC) distributed across a modular Spring Boot backend (3.3K LOC) and an interactive React 19 frontend (6.6K LOC). Frontend code is larger due to rich administrative and examination view components.",
        "Low System-Wide Cyclomatic Complexity: The average cyclomatic complexity is 1.67 across 172 methods. Only one method (startExam with CC=12) exceeds the low complexity threshold, primarily due to combined date/time range validations and exam status lifecycle transitions.",
        "Halstead Maintenance Indicators: High Halstead Volume (393.3K in frontend vs 237.6K in backend) highlights extensive UI state variations in React pages such as QuestionBank.jsx and ExamPortal.jsx. Modularization into smaller atomic subcomponents is recommended.",
        "Transaction Safety & Integrity: Exam scoring and submission routines (calculateAndSaveResult, submitExam, saveAnswer) employ database transactions (@Transactional) and defensive guard clauses ensuring zero state corruption during network drops or tab switching.",
        "Function Point Density: An unadjusted function point tally of 330 points reflects substantial functional coverage for an academic examination portal (multi-role auth, question banking, active exam countdown, live violation monitoring, and grading)."
    ]
    for idx, f in enumerate(findings, 1):
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.cell(6, 4.5, f"{idx}.", 0, 0, "L")
        pdf.set_font("Helvetica", "", 8.5)
        pdf.multi_cell(184, 4.5, f)
        pdf.ln(2)

    pdf.ln(3)
    section_heading("8. Deliverable Sign-off & Audit Summary")
    pdf.set_font("Helvetica", "", 8.5)
    pdf.multi_cell(190, 4.5, (
        "All measurements presented in this report were gathered directly from uncompiled, actual source files "
        "inside project_SE/. The corresponding machine-readable dataset has been compiled to reports/metrics_summary.json. "
        "No artificial or mock metrics were utilized."
    ))
    pdf.ln(5)

    # Signature card
    pdf.set_fill_color(245, 247, 250)
    pdf.set_draw_color(200, 210, 225)
    pdf.rect(10, pdf.get_y(), 190, 22, 'DF')
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.cell(95, 6, "  Report ID: SE-S10-METRICS-2026", 0, 0, "L")
    pdf.cell(95, 6, "Status: FINAL VERIFIED", 0, 1, "R")
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(95, 5, "  Audited By: Antigravity Static Analysis Suite", 0, 0, "L")
    pdf.cell(95, 5, "Session: Academic Session 10", 0, 1, "R")

    out_pdf = Path(r"c:\Users\mridu\web development\project_SE\reports\Software_Metrics_Complexity_Analysis_Report.pdf")
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(out_pdf))
    print(f"Report generated successfully at: {out_pdf}")

if __name__ == "__main__":
    build_pdf()