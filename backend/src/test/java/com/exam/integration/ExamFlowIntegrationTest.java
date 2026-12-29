package com.exam.integration;

import com.exam.entity.Course;
import com.exam.entity.Role;
import com.exam.entity.Subject;
import com.exam.entity.User;
import com.exam.repository.*;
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

import java.util.List;
import java.util.Map;

import static org.hamcrest.Matchers.*;
import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
@DisplayName("Integration Tests - Faculty Create Exam & Student Exam Attempt Flow")
class ExamFlowIntegrationTest {

    @Autowired private MockMvc mockMvc;
    @Autowired private ObjectMapper objectMapper;
    @Autowired private PasswordEncoder passwordEncoder;
    @Autowired private UserRepository userRepository;
    @Autowired private CourseRepository courseRepository;
    @Autowired private SubjectRepository subjectRepository;
    @Autowired private ExamRepository examRepository;
    @Autowired private QuestionRepository questionRepository;
    @Autowired private ExamAttemptRepository attemptRepository;
    @Autowired private ResultRepository resultRepository;
    @Autowired private AnswerRepository answerRepository;
    @Autowired private ExamQuestionRepository examQuestionRepository;

    private static final String FACULTY_EMAIL = "qa.flow.faculty@test.local";
    private static final String STUDENT_EMAIL = "qa.flow.student@test.local";
    private static final String TEST_PASS = "FlowPass#2026";

    private Subject subject;
    private Long createdExamId;
    private Long createdQuestionId;

    @BeforeEach
    void setUp() {
        cleanup();

        User faculty = new User();
        faculty.setName("QA Flow Faculty");
        faculty.setEmail(FACULTY_EMAIL);
        faculty.setPassword(passwordEncoder.encode(TEST_PASS));
        faculty.setRole(Role.FACULTY);
        faculty.setActive(true);
        userRepository.save(faculty);

        User student = new User();
        student.setName("QA Flow Student");
        student.setEmail(STUDENT_EMAIL);
        student.setPassword(passwordEncoder.encode(TEST_PASS));
        student.setRole(Role.STUDENT);
        student.setActive(true);
        userRepository.save(student);

        Course course = courseRepository.findByCode("QA-COURSE").orElseGet(() -> {
            Course c = new Course();
            c.setCode("QA-COURSE");
            c.setName("QA Engineering");
            c.setDescription("Isolated test course");
            return courseRepository.save(c);
        });

        subject = subjectRepository.findByCode("QA101").orElseGet(() -> {
            Subject s = new Subject();
            s.setCode("QA101");
            s.setName("Software Testing");
            s.setCourse(course);
            return subjectRepository.save(s);
        });
    }

    @AfterEach
    void cleanup() {
        if (createdExamId != null) {
            attemptRepository.findByExamId(createdExamId).forEach(attempt -> {
                resultRepository.findByExamAttemptId(attempt.getId()).ifPresent(resultRepository::delete);
                answerRepository.findByExamAttemptId(attempt.getId()).forEach(answerRepository::delete);
                attemptRepository.delete(attempt);
            });
            examRepository.findById(createdExamId).ifPresent(examRepository::delete);
            createdExamId = null;
        }
        if (createdQuestionId != null) {
            questionRepository.findById(createdQuestionId).ifPresent(questionRepository::delete);
            createdQuestionId = null;
        }
        userRepository.findByEmail(STUDENT_EMAIL).ifPresent(userRepository::delete);
        userRepository.findByEmail(FACULTY_EMAIL).ifPresent(userRepository::delete);
    }

    private String loginAndGetToken(String email) throws Exception {
        MvcResult res = mockMvc.perform(post("/api/auth/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(Map.of("email", email, "password", TEST_PASS))))
                .andExpect(status().isOk())
                .andReturn();
        return objectMapper.readTree(res.getResponse().getContentAsString()).get("token").asText();
    }

    @Test
    @DisplayName("Faculty creates question & published exam, then Student starts, saves answer, and submits exam")
    void fullCreateExamAndStudentTakeExamFlow() throws Exception {
        String facultyToken = loginAndGetToken(FACULTY_EMAIL);
        String studentToken = loginAndGetToken(STUDENT_EMAIL);

        // 1. Faculty fetches subjects
        mockMvc.perform(get("/api/faculty/subjects")
                        .header("Authorization", "Bearer " + facultyToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[*].code", hasItem("QA101")));

        // 2. Faculty creates a question
        MvcResult qRes = mockMvc.perform(post("/api/faculty/questions")
                        .header("Authorization", "Bearer " + facultyToken)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(Map.of(
                                "text", "Which HTTP status code means Created?",
                                "optionA", "200",
                                "optionB", "201",
                                "optionC", "400",
                                "optionD", "500",
                                "correctOption", "B",
                                "marks", 10,
                                "subjectId", subject.getId()
                        ))))
                .andExpect(status().isOk())
                .andReturn();
        createdQuestionId = objectMapper.readTree(qRes.getResponse().getContentAsString()).get("id").asLong();

        // 3. Faculty creates a PUBLISHED exam without attaching questions yet, then attaches via /exams/{id}/questions
        MvcResult examRes = mockMvc.perform(post("/api/faculty/exams")
                        .header("Authorization", "Bearer " + facultyToken)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(Map.of(
                                "title", "QA Live Demo Exam",
                                "description", "End-to-end flow check",
                                "subjectId", subject.getId(),
                                "duration", 30,
                                "totalMarks", 10,
                                "passingMarks", 4,
                                "status", "PUBLISHED",
                                "instructions", "Select the best option.",
                                "questionIds", List.of()
                        ))))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("PUBLISHED"))
                .andReturn();
        createdExamId = objectMapper.readTree(examRes.getResponse().getContentAsString()).get("id").asLong();

        // Attach question via ExamQuestionsManager endpoint
        mockMvc.perform(post("/api/faculty/exams/" + createdExamId + "/questions")
                        .header("Authorization", "Bearer " + facultyToken)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(Map.of("questionId", createdQuestionId, "orderIndex", 1))))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id").value(createdQuestionId));

        mockMvc.perform(get("/api/faculty/exams/" + createdExamId + "/questions")
                        .header("Authorization", "Bearer " + facultyToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$", hasSize(1)));

        // 4. Student sees the exam in /api/student/exams
        mockMvc.perform(get("/api/student/exams")
                        .header("Authorization", "Bearer " + studentToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[?(@.id == " + createdExamId + ")].totalQuestions", hasItem(1)));

        // 5. Student starts the exam
        MvcResult startRes = mockMvc.perform(post("/api/student/exam/" + createdExamId + "/start")
                        .header("Authorization", "Bearer " + studentToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.questions", hasSize(1)))
                .andReturn();
        JsonNode startJson = objectMapper.readTree(startRes.getResponse().getContentAsString());
        long attemptId = startJson.get("attempt").get("id").asLong();

        // 6. Student selects option B and marks for review
        mockMvc.perform(post("/api/student/exam/save-answer")
                        .header("Authorization", "Bearer " + studentToken)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(Map.of(
                                "attemptId", attemptId,
                                "questionId", createdQuestionId,
                                "selectedOption", "B",
                                "markedForReview", true
                        ))))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.selectedOption").value("B"))
                .andExpect(jsonPath("$.markedForReview").value(true));

        // 7. Student submits exam and receives graded result
        mockMvc.perform(post("/api/student/exam/" + attemptId + "/submit")
                        .header("Authorization", "Bearer " + studentToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.marksObtained").value(10))
                .andExpect(jsonPath("$.totalMarks").value(10))
                .andExpect(jsonPath("$.percentage").value(100.0))
                .andExpect(jsonPath("$.passed").value(true));
    }
}
