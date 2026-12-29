import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { facultyService } from '../../services/api';
import { useToast } from '../../context/ToastContext';
import { ArrowLeft, Save, Sparkles, CheckSquare, Square } from 'lucide-react';

const CreateExam = () => {
  const { id } = useParams();
  const isEditMode = !!id;
  const navigate = useNavigate();
  const { addToast } = useToast();

  const [subjects, setSubjects] = useState([]);
  const [questions, setQuestions] = useState([]);
  const [selectedQuestionIds, setSelectedQuestionIds] = useState([]);
  const [loading, setLoading] = useState(false);

  const [formData, setFormData] = useState({
    title: '',
    description: '',
    subjectId: '',
    durationMinutes: 30,
    totalMarks: 20,
    passingPercentage: 40,
    status: 'PUBLISHED',
    instructions:
      '1. Maintain full screen at all times.\n2. Tab switching is strictly recorded as a violation.\n3. Automatic submission will occur if timer runs out.',
    startTime: '',
    endTime: '',
  });

  useEffect(() => {
    fetchSubjects();
    fetchQuestions();
    if (isEditMode) {
      loadExamData();
    }
  }, [id]);

  const fetchSubjects = async () => {
    try {
      const res = await facultyService.getSubjects();
      setSubjects(res.data);
      if (res.data.length > 0) {
        setFormData((prev) => ({
          ...prev,
          subjectId: prev.subjectId || String(res.data[0].id),
        }));
      }
    } catch (err) {
      console.error('Failed to load subjects', err);
      addToast('Failed to load subjects', 'error');
    }
  };

  const fetchQuestions = async () => {
    try {
      const res = await facultyService.getQuestions();
      setQuestions(res.data || []);
    } catch (err) {
      console.error('Failed to load question bank', err);
    }
  };

  const loadExamData = async () => {
    try {
      const [examsRes, assignedRes] = await Promise.all([
        facultyService.getExams(),
        facultyService.getExamQuestions(id),
      ]);
      const existing = examsRes.data.find((e) => e.id === parseInt(id, 10));
      if (existing) {
        setFormData({
          title: existing.title || '',
          description: existing.description || '',
          subjectId: existing.subjectId ? String(existing.subjectId) : '',
          durationMinutes: existing.durationMinutes || existing.duration || 30,
          totalMarks: existing.totalMarks || 20,
          passingPercentage: existing.passingPercentage || 40,
          status: existing.status || 'PUBLISHED',
          instructions: existing.instructions || '',
          startTime: existing.startTime ? String(existing.startTime).substring(0, 16) : '',
          endTime: existing.endTime ? String(existing.endTime).substring(0, 16) : '',
        });
      }
      if (Array.isArray(assignedRes.data)) {
        setSelectedQuestionIds(assignedRes.data.map((q) => q.id));
      }
    } catch (err) {
      console.error(err);
      addToast('Failed to load existing exam data', 'error');
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const toggleQuestion = (qId) => {
    setSelectedQuestionIds((prev) =>
      prev.includes(qId) ? prev.filter((item) => item !== qId) : [...prev, qId]
    );
  };

  const handleSelectAllQuestions = () => {
    if (selectedQuestionIds.length === questions.length) {
      setSelectedQuestionIds([]);
    } else {
      setSelectedQuestionIds(questions.map((q) => q.id));
    }
  };

  const handleFillDemo = () => {
    const defaultSubjectId = formData.subjectId || (subjects[0]?.id ? String(subjects[0].id) : '');
    const allIds = questions.map((q) => q.id);
    const demoTotalMarks =
      questions.length > 0
        ? questions.reduce((sum, q) => sum + (q.marks || 1), 0)
        : 20;

    setFormData((prev) => ({
      ...prev,
      title: 'Demo Assessment: Data Structures & Algorithms',
      description: 'Live demo test covering arrays, trees, hashing, and complexity analysis.',
      subjectId: defaultSubjectId,
      durationMinutes: 30,
      totalMarks: demoTotalMarks,
      passingPercentage: 40,
      status: 'PUBLISHED',
      instructions:
        '1. Read each MCQ carefully before selecting an option.\n2. Your answers auto-save immediately on selection.\n3. Avoid switching tabs during the examination.',
      startTime: '',
      endTime: '',
    }));
    setSelectedQuestionIds(allIds);
    addToast(
      allIds.length > 0
        ? `Demo exam filled with ${allIds.length} question(s) selected!`
        : 'Demo exam details filled! Add questions from Question Bank if needed.',
      'info'
    );
  };

  const formatLocalDateTime = (val) => {
    if (!val) return null;
    return val.length === 16 ? `${val}:00` : val;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.title.trim()) {
      addToast('Examination title is required', 'warning');
      return;
    }
    if (!formData.subjectId) {
      addToast('Please select a subject', 'warning');
      return;
    }

    setLoading(true);
    try {
      const durationVal = parseInt(formData.durationMinutes, 10);
      const totalMarksVal = parseInt(formData.totalMarks, 10);
      const passingPctVal = parseFloat(formData.passingPercentage);
      const passingMarksVal = Math.max(1, Math.round((totalMarksVal * passingPctVal) / 100));

      const payload = {
        title: formData.title.trim(),
        description: formData.description.trim(),
        subjectId: parseInt(formData.subjectId, 10),
        duration: durationVal,
        totalMarks: totalMarksVal,
        passingMarks: passingMarksVal,
        status: formData.status,
        instructions: formData.instructions,
        startTime: formatLocalDateTime(formData.startTime),
        endTime: formatLocalDateTime(formData.endTime),
        questionIds: selectedQuestionIds,
      };

      if (isEditMode) {
        await facultyService.updateExam(id, payload);
        addToast('Examination updated successfully!', 'success');
        navigate('/faculty/exams');
      } else {
        const res = await facultyService.createExam(payload);
        const createdId = res.data?.id;
        if (selectedQuestionIds.length === 0 && createdId) {
          addToast('Exam created! Now attach questions so students can take it.', 'info');
          navigate(`/faculty/exams/${createdId}/questions`);
        } else {
          addToast('Examination created and ready for students!', 'success');
          navigate('/faculty/exams');
        }
      }
    } catch (err) {
      console.error(err);
      const fieldErrors = err.response?.data?.errors;
      const firstFieldError = fieldErrors ? Object.values(fieldErrors)[0] : null;
      addToast(
        firstFieldError || err.response?.data?.message || 'Failed to save examination',
        'error'
      );
    } finally {
      setLoading(false);
    }
  };

  const selectedMarks = questions
    .filter((q) => selectedQuestionIds.includes(q.id))
    .reduce((sum, q) => sum + (q.marks || 1), 0);

  return (
    <div style={{ maxWidth: '880px', margin: '0 auto' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
        <button
          onClick={() => navigate('/faculty/exams')}
          className="btn btn-secondary btn-sm"
          style={{ gap: '0.4rem' }}
        >
          <ArrowLeft size={14} /> Back to Exams
        </button>

        {!isEditMode && (
          <button
            type="button"
            onClick={handleFillDemo}
            className="btn btn-secondary btn-sm"
            style={{ gap: '0.4rem', color: '#818CF8', borderColor: 'rgba(129, 140, 248, 0.4)' }}
          >
            <Sparkles size={14} /> Fill Demo Exam
          </button>
        )}
      </div>

      <div className="glass-card" style={{ padding: '2.5rem' }}>
        <div style={{ marginBottom: '2rem' }}>
          <h1 style={{ fontSize: '1.75rem', marginBottom: '0.35rem' }}>
            {isEditMode ? 'Modify Examination Settings' : 'Create New Examination'}
          </h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
            Configure assessment parameters, schedule, questions, and proctoring guidelines
          </p>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">Examination Title *</label>
            <input
              type="text"
              name="title"
              className="form-input"
              placeholder="e.g. Midterm Evaluation: Data Structures & Algorithms"
              value={formData.title}
              onChange={handleChange}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Description</label>
            <textarea
              name="description"
              className="form-textarea"
              rows="3"
              placeholder="Overview of syllabus or objectives covered..."
              value={formData.description}
              onChange={handleChange}
            />
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.25rem' }}>
            <div className="form-group">
              <label className="form-label">Subject *</label>
              <select
                name="subjectId"
                className="form-select"
                value={formData.subjectId}
                onChange={handleChange}
                required
              >
                {subjects.length === 0 && <option value="">No subjects found</option>}
                {subjects.map((sub) => (
                  <option key={sub.id} value={sub.id}>
                    {sub.code} - {sub.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label className="form-label">Examination Status</label>
              <select
                name="status"
                className="form-select"
                value={formData.status}
                onChange={handleChange}
              >
                <option value="PUBLISHED">PUBLISHED (Accessible to students now)</option>
                <option value="SCHEDULED">SCHEDULED (Visible on student portal)</option>
                <option value="ACTIVE">ACTIVE (Accepting attempts)</option>
                <option value="DRAFT">DRAFT (Hidden from students)</option>
                <option value="COMPLETED">COMPLETED (Concluded)</option>
              </select>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '1.25rem' }}>
            <div className="form-group">
              <label className="form-label">Duration (Minutes) *</label>
              <input
                type="number"
                name="durationMinutes"
                className="form-input"
                min="1"
                max="360"
                value={formData.durationMinutes}
                onChange={handleChange}
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label">Total Marks *</label>
              <input
                type="number"
                name="totalMarks"
                className="form-input"
                min="1"
                value={formData.totalMarks}
                onChange={handleChange}
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label">Passing Percentage (%) *</label>
              <input
                type="number"
                name="passingPercentage"
                className="form-input"
                min="1"
                max="100"
                value={formData.passingPercentage}
                onChange={handleChange}
                required
              />
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.25rem' }}>
            <div className="form-group">
              <label className="form-label">Start Window (Optional)</label>
              <input
                type="datetime-local"
                name="startTime"
                className="form-input"
                value={formData.startTime}
                onChange={handleChange}
              />
            </div>

            <div className="form-group">
              <label className="form-label">End Window (Optional)</label>
              <input
                type="datetime-local"
                name="endTime"
                className="form-input"
                value={formData.endTime}
                onChange={handleChange}
              />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Instructions & Proctoring Rules</label>
            <textarea
              name="instructions"
              className="form-textarea"
              rows="3"
              placeholder="Candidate instructions displayed before test begins..."
              value={formData.instructions}
              onChange={handleChange}
            />
          </div>

          {/* Attach Questions directly from Bank */}
          <div className="form-group" style={{ marginTop: '1.5rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.6rem' }}>
              <label className="form-label" style={{ marginBottom: 0 }}>
                Attach Questions from Bank ({selectedQuestionIds.length} selected • {selectedMarks} marks)
              </label>
              {questions.length > 0 && (
                <button
                  type="button"
                  onClick={handleSelectAllQuestions}
                  className="btn btn-secondary btn-sm"
                >
                  {selectedQuestionIds.length === questions.length ? 'Deselect All' : 'Select All'}
                </button>
              )}
            </div>

            {questions.length === 0 ? (
              <div
                style={{
                  padding: '1rem',
                  borderRadius: 'var(--radius-md)',
                  border: '1px dashed var(--border-color)',
                  color: 'var(--text-muted)',
                  fontSize: '0.85rem',
                }}
              >
                No questions in your Question Bank yet. You can add questions after creating the exam or from the Question Bank page.
              </div>
            ) : (
              <div
                style={{
                  maxHeight: '220px',
                  overflowY: 'auto',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '0.5rem',
                  padding: '0.75rem',
                  borderRadius: 'var(--radius-md)',
                  border: '1px solid var(--border-color)',
                  background: 'rgba(255, 255, 255, 0.02)',
                }}
              >
                {questions.map((q) => {
                  const checked = selectedQuestionIds.includes(q.id);
                  return (
                    <div
                      key={q.id}
                      onClick={() => toggleQuestion(q.id)}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.75rem',
                        padding: '0.6rem 0.75rem',
                        borderRadius: 'var(--radius-sm)',
                        cursor: 'pointer',
                        background: checked ? 'rgba(99, 102, 241, 0.14)' : 'transparent',
                        border: `1px solid ${checked ? 'rgba(99, 102, 241, 0.45)' : 'transparent'}`,
                      }}
                    >
                      {checked ? (
                        <CheckSquare size={16} color="#818CF8" style={{ flexShrink: 0 }} />
                      ) : (
                        <Square size={16} color="var(--text-muted)" style={{ flexShrink: 0 }} />
                      )}
                      <span style={{ flex: 1, fontSize: '0.875rem', color: '#E5E7EB' }}>
                        {q.questionText || q.text}
                      </span>
                      <span style={{ fontSize: '0.75rem', color: '#10B981', fontWeight: '600' }}>
                        {q.marks || 1}m
                      </span>
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '1rem', marginTop: '2rem' }}>
            <button
              type="button"
              onClick={() => navigate('/faculty/exams')}
              className="btn btn-secondary"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="btn btn-primary"
              disabled={loading}
              style={{ gap: '0.5rem' }}
            >
              <Save size={16} />
              {loading ? 'Saving Examination...' : isEditMode ? 'Update Examination' : 'Create Examination'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CreateExam;
