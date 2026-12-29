package com.exam.repository;

import com.exam.entity.ExamQuestion;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface ExamQuestionRepository extends JpaRepository<ExamQuestion, Long> {
    List<ExamQuestion> findByExamIdOrderByQuestionOrderAsc(Long examId);
    Optional<ExamQuestion> findByExamIdAndQuestionId(Long examId, Long questionId);
    void deleteByExamId(Long examId);
    void deleteByExamIdAndQuestionId(Long examId, Long questionId);
    long countByExamId(Long examId);
    boolean existsByExamIdAndQuestionId(Long examId, Long questionId);
}
