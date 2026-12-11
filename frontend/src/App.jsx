import { useCallback, useEffect, useMemo, useState } from 'react'
import { BrowserRouter, NavLink, Route, Routes, useNavigate, useParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  BarChart3, BookOpen, ChevronLeft, ChevronRight, Clock3, Headphones,
  Languages, LayoutDashboard, LogOut, Menu, Mic2, Play, Search, Trophy,
  UserRound, Volume2
} from 'lucide-react'

const API_BASE_URL = (
  import.meta.env.VITE_API_URL || (import.meta.env.DEV ? 'http://127.0.0.1:8000/api' : '/api')
).replace(/\/+$/, '')
let activePronunciationAudio = null

function apiUrl(path) {
  return `${API_BASE_URL}${path}`
}

async function fetchApi(path, options) {
  try {
    const response = await fetch(apiUrl(path), options)
    if (!response.headers.get('content-type')?.includes('application/json')) {
      throw new Error(`The API returned an unexpected response (${response.status}). Check the API route and backend configuration.`)
    }
    return response
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error('Could not reach the API. Check that the backend is online and the API URL is correct.')
    }
    throw error
  }
}

function stopPronunciationAudio() {
  if (!activePronunciationAudio) return
  activePronunciationAudio.pause()
  activePronunciationAudio.currentTime = 0
  activePronunciationAudio = null
}

function Brand() {
  return <div className="brand"><span className="brand-mark">H</span><div><strong>HSK</strong><b>MASTERCLASS</b></div></div>
}

function speak(text, speed = 1, onStatus) {
  if (!('speechSynthesis' in window) || typeof SpeechSynthesisUtterance === 'undefined') {
    onStatus?.('Speech synthesis is not supported by this browser.')
    return false
  }

  window.speechSynthesis.cancel()
  const utterance = new SpeechSynthesisUtterance(text)
  utterance.lang = 'zh-CN'
  utterance.rate = Number(speed)
  utterance.pitch = 1
  utterance.volume = 1

  const chooseVoice = () => {
    const voices = window.speechSynthesis.getVoices()
    const voice = voices.find(v => v.lang?.toLowerCase().replace('_', '-').startsWith('zh-cn'))
      || voices.find(v => v.lang?.toLowerCase().startsWith('zh'))
    if (voice) {
      utterance.voice = voice
      return true
    }
    return false
  }
  const hasMandarinVoice = chooseVoice()
  if (!hasMandarinVoice) {
    onStatus?.('No Mandarin zh-CN voice is installed. Install a Chinese speech voice or use recorded audio.')
    return false
  }
  window.speechSynthesis.addEventListener?.('voiceschanged', chooseVoice, { once: true })

  utterance.onstart = () => onStatus?.('Playing...')
  utterance.onend = () => onStatus?.('Playback complete')
  utterance.onerror = event => {
    const message = event.error === 'synthesis-unavailable'
      ? 'A Mandarin voice is unavailable. Please install or enable a zh-CN system voice.'
      : `Pronunciation could not play (${event.error}).`
    onStatus?.(message)
  }

  window.speechSynthesis.resume()
  window.speechSynthesis.speak(utterance)
  return true
}

function Header({ student }) {
  const [open, setOpen] = useState(false)
  return <header className="topbar">
    <NavLink to="/" className="brand-link"><Brand /></NavLink>
    <button className="menu-button" onClick={() => setOpen(!open)} aria-label="Toggle menu"><Menu /></button>
    <nav className={open ? 'nav open' : 'nav'}>
      <NavLink to="/" end onClick={() => setOpen(false)}>Home</NavLink>
      <NavLink to="/dashboard" onClick={() => setOpen(false)}>Learning</NavLink>
      <NavLink to="/quiz/HSK1" onClick={() => setOpen(false)}>Examinations</NavLink>
      {student ? <NavLink className="profile-link" to="/dashboard" onClick={() => setOpen(false)}><UserRound size={18} /> {student.full_name}</NavLink> :
        <NavLink className="header-cta" to="/register" onClick={() => setOpen(false)}>Start learning</NavLink>}
    </nav>
  </header>
}

function Landing() {
  const navigate = useNavigate()
  const features = [
    [Headphones, 'Active listening', 'Train with real Mandarin dialogue and listening drills.'],
    [Languages, 'Language mastery', 'Build vocabulary, grammar and sentence confidence.'],
    [Trophy, 'Exam readiness', 'Use realistic attempts and measurable progress.'],
  ]
  return <main>
    <section className="hero">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="hero-copy">
        <span className="eyebrow">Mandarin examination preparation</span>
        <h1>Your Next HSK Examination <em>Starts Here.</em></h1>
        <p>Build your Mandarin confidence through interactive quizzes, vocabulary practice, listening exercises and realistic HSK examinations.</p>
        <div className="hero-actions">
          <button className="button primary" onClick={() => navigate('/register')}>Start learning <ChevronRight size={18} /></button>
          <button className="button secondary" onClick={() => navigate('/quiz/HSK1')}>Explore examinations</button>
        </div>
      </motion.div>
      <motion.div initial={{ opacity: 0, scale: .96 }} animate={{ opacity: 1, scale: 1 }} className="hero-visual">
        <div className="hanzi-card"><span>汉语</span><b>Hànyǔ</b><small>MASTER CHINESE</small></div>
        <div className="floating-stat"><span>HSK 1–2</span><small>Focused practice</small></div>
        <div className="floating-score"><Trophy size={20} /><div><strong>Your pace</strong><small>Progress saved as you learn</small></div></div>
      </motion.div>
    </section>
    <section className="level-section">
      <div className="section-heading"><span>CHOOSE YOUR LEVEL</span><h2>A clear path to HSK success</h2></div>
      <div className="level-grid">
        {[['HSK1', 'Beginner', '150+', 'Essential vocabulary'], ['HSK2', 'Elementary', '300+', 'Everyday communication']].map(([level, name, words, focus]) =>
          <article className="level-card" key={level}>
            <div className="level-number">{level.replace('HSK', '')}</div>
            <div><span>{name}</span><h3>{level}</h3><p>{focus}</p></div>
            <div className="level-meta"><strong>{words}</strong><small>practice words</small></div>
            <button className="text-button" onClick={() => navigate(`/quiz/${level}`)}>Enter learning <ChevronRight size={16} /></button>
          </article>)}
      </div>
    </section>
    <section className="features">
      {features.map(([Icon, title, text]) => <article key={title}><div className="feature-icon"><Icon /></div><h3>{title}</h3><p>{text}</p></article>)}
    </section>
  </main>
}

function Register() {
  const navigate = useNavigate()
  const [form, setForm] = useState({ full_name: '', index_number: '', hsk_level: 'HSK1', email: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const submit = async e => {
    e.preventDefault(); setLoading(true); setError('')
    try {
      const res = await fetchApi('/students/register/', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(form) })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Registration failed')
      localStorage.setItem('hsk_student', JSON.stringify(data))
      window.dispatchEvent(new Event('hsk-student-updated'))
      navigate('/dashboard')
    } catch (err) { setError(err.message) } finally { setLoading(false) }
  }
  return <main className="auth-page">
    <motion.form initial={{ opacity:0, y:12 }} animate={{ opacity:1, y:0 }} className="auth-card" onSubmit={submit}>
      <span className="eyebrow">Create your account</span><h1>Begin your HSK journey</h1>
      {error && <div className="alert error">{error}</div>}
      <label>Full name<input required value={form.full_name} onChange={e => setForm({...form, full_name:e.target.value})} placeholder="e.g. Li Wei" /></label>
      <label>University index number<input required value={form.index_number} onChange={e => setForm({...form, index_number:e.target.value})} placeholder="e.g. HSK-2026-001" /></label>
      <label>HSK level<select value={form.hsk_level} onChange={e => setForm({...form, hsk_level:e.target.value})}><option value="HSK1">HSK 1</option><option value="HSK2">HSK 2</option></select></label>
      <label>Optional email<input type="email" value={form.email} onChange={e => setForm({...form, email:e.target.value})} placeholder="student@university.edu" /></label>
      <label className="privacy"><input type="checkbox" required /> I agree to the use of my name and index number for learning records.</label>
      <button className="button primary wide" disabled={loading}>{loading ? 'Creating account...' : 'Create student account'}</button>
    </motion.form>
  </main>
}

function Dashboard() {
  const student = useMemo(() => JSON.parse(localStorage.getItem('hsk_student') || 'null'), [])
  const navigate = useNavigate()
  const [progress, setProgress] = useState({
    questions_attempted: 0,
    correct_answers: 0,
    average_score: 0,
    vocabulary_mastered: 0,
    vocabulary_seen: 0,
    readiness_percent: 0,
    category_stats: {},
  })
  const [progressError, setProgressError] = useState('')
  const level = student?.hsk_level || 'HSK1'
  useEffect(() => {
    if (!student?.internal_id) return
    fetchApi(`/students/${student.internal_id}/progress/`)
      .then(response => {
        if (!response.ok) throw new Error('Could not load your saved progress.')
        return response.json()
      })
      .then(setProgress)
      .catch(error => setProgressError(error.message))
  }, [student?.internal_id])
  const accuracy = progress.questions_attempted
    ? Math.round(progress.correct_answers * 100 / progress.questions_attempted)
    : 0
  const readinessMessage = progress.questions_attempted
    ? `Your overall practice accuracy is ${accuracy}%. Keep practising to build exam readiness.`
    : 'Complete a quiz to begin tracking your preparation.'
  const readinessTitle = progress.questions_attempted
    ? progress.readiness_percent >= 80 ? 'Strong Preparation'
      : progress.readiness_percent >= 60 ? 'Almost Ready'
        : progress.readiness_percent >= 40 ? 'Developing'
          : 'Needs Improvement'
    : 'Not started'
  const items = [
    [BookOpen,'Quiz Centre','Practice question sets',`/quiz/${level}`],
    [Languages,'Vocabulary','Words and flashcards','/vocabulary'],
    [Mic2,'Pronunciation','Listen and repeat','/quiz/'+level],
    [Headphones,'Listening','Dialogue and audio practice','/quiz/'+level],
    [LayoutDashboard,'Reading','Comprehension passages','/quiz/'+level],
    [Clock3,'Mock Examination','Timed HSK simulation','/mock/'+level],
  ]
  return <main className="dashboard">
    <aside className="sidebar">
      <Brand />
      <nav>
        <NavLink to="/dashboard" className="active"><LayoutDashboard />Overview</NavLink>
        <NavLink to={`/quiz/${level}`}><BookOpen />Quiz Centre</NavLink>
        <NavLink to="/vocabulary"><Languages />Vocabulary</NavLink>
        <NavLink to={`/mock/${level}`}><Clock3 />Mock Exam</NavLink>
        <NavLink to="/results"><BarChart3 />My Results</NavLink>
      </nav>
      <button className="logout" onClick={() => {localStorage.removeItem('hsk_student'); window.dispatchEvent(new Event('hsk-student-updated')); navigate('/')}}><LogOut />Sign out</button>
    </aside>
    <section className="dashboard-main">
      <div className="dashboard-head"><div><span>STUDENT DASHBOARD</span><h1>你好, {student?.full_name?.split(' ')[0] || 'Student'}!</h1></div><div className="student-chip"><b>{level}</b><small>{student?.index_number || 'Guest'}</small></div></div>
      <div className="stats-grid">
        <div><small>Questions attempted</small><strong>{progress.questions_attempted}</strong><span>{progress.quiz_attempts || 0} completed quizzes</span></div>
        <div><small>Average score</small><strong>{progress.average_score}%</strong><span>{progress.correct_answers} correct answers</span></div>
        <div><small>Vocabulary mastered</small><strong>{progress.vocabulary_mastered}</strong><span>{progress.vocabulary_seen} unique words practised</span></div>
      </div>
      {progressError && <p className="progress-error" role="alert">{progressError}</p>}
      <h2 className="dashboard-title">Your learning centres</h2>
      <div className="learning-grid">
        {items.map(([Icon,title,text,to]) => <button key={title} onClick={() => navigate(to)} className="learning-card"><Icon /><div><h3>{title}</h3><p>{text}</p></div><ChevronRight /></button>)}
      </div>
      <article className="readiness-card"><div><span>EXAMINATION READINESS</span><h2>{readinessTitle}</h2><p>{readinessMessage}</p></div><div className="readiness-ring"><strong>{progress.readiness_percent}%</strong></div></article>
    </section>
  </main>
}

function QuizRoute() {
  const { level = 'HSK1' } = useParams()
  return <Quiz key={level} level={level} />
}

function Quiz({ level = 'HSK1' }) {
  const student = useMemo(() => JSON.parse(localStorage.getItem('hsk_student') || 'null'), [])
  const sessionKey = `hsk.quiz.${student?.internal_id || 'guest'}.${level}`
  const savedSession = useMemo(() => {
    try {
      return JSON.parse(localStorage.getItem(sessionKey) || 'null')
    } catch {
      return null
    }
  }, [sessionKey])
  const [questions, setQuestions] = useState(savedSession?.questions || [])
  const [index, setIndex] = useState(savedSession?.index || 0)
  const [selected, setSelected] = useState(savedSession?.selected || {})
  const [submitted, setSubmitted] = useState(savedSession?.submitted || false)
  const [review, setReview] = useState(savedSession?.review || [])
  const [restoredSession, setRestoredSession] = useState(Boolean(savedSession?.questions?.length))
  const [pronunciationStatus, setPronunciationStatus] = useState('')
  const [playbackSpeed, setPlaybackSpeed] = useState(1)
  const [loading, setLoading] = useState(!savedSession?.questions?.length)
  const [loadError, setLoadError] = useState('')
  const [quizVersion, setQuizVersion] = useState(0)
  useEffect(() => {
    if (questions.length) return undefined
    let active = true
    fetchApi(`/questions/?level=${level}&limit=10`)
      .then(response => {
        if (!response.ok) throw new Error('Could not load questions. Please try again.')
        return response.json()
      })
      .then(data => {
        if (!active) return
        setQuestions(data)
        setIndex(0)
        setSelected({})
        setSubmitted(false)
        setReview([])
        setRestoredSession(false)
      })
      .catch(error => {
        if (active) setLoadError(error.message)
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => { active = false }
  }, [level, quizVersion, questions.length])
  useEffect(() => {
    if (!questions.length) return
    localStorage.setItem(sessionKey, JSON.stringify({
      questions,
      index,
      selected,
      submitted,
      review,
      updatedAt: new Date().toISOString(),
    }))
  }, [sessionKey, questions, index, selected, submitted, review])
  const current = questions[index]
  useEffect(() => {
    return stopPronunciationAudio
  }, [index, level])
  const playRecordedPronunciation = async () => {
    if (!current?.audio_url) {
      setPronunciationStatus('Recorded Mandarin audio is unavailable for this question.')
      return
    }
    stopPronunciationAudio()
    const audio = new Audio()
    activePronunciationAudio = audio
    audio.pause()
    audio.src = current.audio_url
    audio.playbackRate = playbackSpeed
    audio.onplaying = () => setPronunciationStatus('Playing recorded Mandarin pronunciation...')
    audio.onended = () => setPronunciationStatus('Playback complete')
    audio.onerror = () => setPronunciationStatus('The audio recording could not be loaded.')
    try {
      await audio.play()
    } catch {
      setPronunciationStatus('Playback was blocked. Select Play again.')
    }
  }
  const choose = id => { if (!submitted) setSelected(s => ({...s,[current.id]:id})) }
  const startNewQuiz = () => {
    localStorage.removeItem(sessionKey)
    setLoading(true)
    setLoadError('')
    setQuestions([])
    setIndex(0)
    setSelected({})
    setSubmitted(false)
    setReview([])
    setRestoredSession(false)
    setQuizVersion(version => version + 1)
  }
  const submit = async () => {
    try {
      const answers = questions.map(q => ({
        question: q.id,
        selected_option: selected[q.id] || null,
      }))
      const response = await fetchApi('/questions/grade/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          answers,
          student_id: JSON.parse(localStorage.getItem('hsk_student') || 'null')?.internal_id,
        }),
      })
      const data = await response.json()
      if (!response.ok) throw new Error('Could not grade this quiz')
      setReview(data.review)
      setSubmitted(true)
    } catch (error) {
      window.alert(error.message)
    }
  }
  const score = review.filter(item => item.is_correct).length
  if (loading) return <main className="content-page"><div className="loading">Loading questions...</div></main>
  if (loadError) return <main className="content-page"><div className="empty" role="alert">{loadError}<button className="button primary" onClick={() => {setLoading(true); setLoadError(''); setQuizVersion(version => version + 1)}}>Retry</button></div></main>
  if (!questions.length) return <main className="content-page"><div className="empty">No practice questions found.</div></main>
  return <main className="quiz-page">
    <header className="quiz-header"><div><span>QUIZ CENTRE</span><h1>{level} Practice</h1></div><div className="quiz-header-actions">{submitted && <button className="button secondary" onClick={startNewQuiz}>Start new quiz</button>}<div className="quiz-progress"><b>{index + 1}</b> / {questions.length}</div></div></header>
    {restoredSession && <p className="resume-notice" role="status">Your saved quiz has been restored. Continue where you left off.</p>}
    <div className="quiz-layout">
      <motion.section key={current.id} initial={{opacity:0,x:12}} animate={{opacity:1,x:0}} className="question-card">
        <div className="question-category">{current.category}</div>
        <h2>{current.prompt}</h2>
        {current.pinyin && <p className="pinyin"><strong>Pinyin:</strong> {current.pinyin}</p>}
        <div className="pronunciation-controls">
          <button className="pronounce" onClick={playRecordedPronunciation}><Volume2 /> Play Chinese</button>
          <label>Speed
            <select value={playbackSpeed} onChange={e => setPlaybackSpeed(Number(e.target.value))}>
              <option value={0.75}>0.75x</option>
              <option value={1}>1.0x</option>
              <option value={1.25}>1.25x</option>
            </select>
          </label>
        </div>
        {pronunciationStatus && <p className="pronunciation-status" role="status">{pronunciationStatus}</p>}
        <p className="answer-instruction">Choose the option that gives the meaning.</p>
        <div className="options">
          {current.options.map(option => {
            const active = selected[current.id] === option.id
            const item = review.find(r => r.question === current.id)
            const stateClass = submitted && item?.correct_option === option.id
              ? ' correct'
              : submitted && active && item && !item.is_correct
                ? ' incorrect'
                : ''
            return <button key={option.id} className={(active ? 'option selected' : 'option') + stateClass} onClick={() => choose(option.id)}><span>{option.label}</span>{option.text}</button>
          })}
        </div>
        {submitted && <div className="answer-feedback"><strong>Explanation</strong><p>{current.explanation}</p></div>}
        <div className="question-actions"><button className="button secondary" disabled={index===0} onClick={() => setIndex(index-1)}><ChevronLeft />Previous</button>{index < questions.length-1 ? <button className="button primary" onClick={() => setIndex(index+1)}>Next<ChevronRight /></button> : <button className="button primary" onClick={submit}>Submit quiz</button>}</div>
        {submitted && <div className="final-score">Score: {score} / {questions.length}</div>}
      </motion.section>
      <aside className="question-nav"><h3>Questions</h3><div>{questions.map((q,i)=><button key={q.id} className={`${i===index?'active':''} ${selected[q.id]?'answered':''}`} onClick={() => setIndex(i)}>{i+1}</button>)}</div></aside>
    </div>
  </main>
}

function Vocabulary() {
  const [search, setSearch] = useState('')
  const [pronunciationStatus, setPronunciationStatus] = useState('')
  const words = [
    ['你好','Nǐ hǎo','hello','Greeting'],['朋友','Péngyou','friend','People'],['学校','Xuéxiào','school','School'],
    ['吃','Chī','eat','Common verbs'],['水','Shuǐ','water','Drinks'],['今天','Jīntiān','today','Time'],
  ].filter(w => w.join(' ').toLowerCase().includes(search.toLowerCase()))
  return <main className="content-page"><div className="page-heading"><div><span>VOCABULARY CENTRE</span><h1>Build your word knowledge</h1></div><label className="search"><Search /><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search vocabulary" /></label></div>
    {pronunciationStatus && <p className="pronunciation-status" role="status">{pronunciationStatus}</p>}
    <div className="vocab-grid">{words.map(([hanzi,pinyin,english,topic])=><motion.article whileHover={{y:-4}} className="vocab-card" key={hanzi}><div><span>{topic}</span><button onClick={() => speak(hanzi, 1, setPronunciationStatus)} aria-label={`Pronounce ${hanzi}`}><Play /></button></div><h2>{hanzi}</h2><p>{pinyin}</p><strong>{english}</strong></motion.article>)}</div>
  </main>
}

function MockExamRoute() {
  const { level = 'HSK1' } = useParams()
  return <MockExam key={level} level={level} />
}

function MockExam({ level = 'HSK1' }) {
  const student = useMemo(() => JSON.parse(localStorage.getItem('hsk_student') || 'null'), [])
  const navigate = useNavigate()
  const examKey = `hsk.exam.${student?.internal_id || 'guest'}.${level}`
  const [attempt, setAttempt] = useState(null)
  const [answers, setAnswers] = useState({})
  const [questionIndex, setQuestionIndex] = useState(0)
  const [seconds, setSeconds] = useState(null)
  const [questionBankCount, setQuestionBankCount] = useState(0)
  const [loading, setLoading] = useState(true)
  const [savingAnswer, setSavingAnswer] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [resumed, setResumed] = useState(false)

  useEffect(() => {
    let active = true
    const loadAttempt = async () => {
      setLoading(true)
      setError('')
      try {
        const bankResponse = await fetchApi(`/questions/?level=${level}&syllabus=3.0&limit=60`)
        if (!bankResponse.ok) throw new Error('Could not load the examination question bank.')
        const bankQuestions = await bankResponse.json()
        if (!active) return
        setQuestionBankCount(bankQuestions.length)

        if (!student?.internal_id) return
        let saved = null
        try {
          saved = JSON.parse(localStorage.getItem(examKey) || 'null')
        } catch {
          localStorage.removeItem(examKey)
        }

        let exam = null
        if (saved?.attemptId) {
          const savedResponse = await fetchApi(
            `/attempts/${saved.attemptId}/?student_id=${encodeURIComponent(student.internal_id)}`,
          )
          if (savedResponse.ok) exam = await savedResponse.json()
          else localStorage.removeItem(examKey)
        }
        if (!exam) {
          const activeResponse = await fetchApi(
            `/attempts/active/?student_id=${encodeURIComponent(student.internal_id)}&hsk_level=${level}&syllabus=3.0`,
          )
          if (!activeResponse.ok) throw new Error('Could not check for a saved examination.')
          const activeResult = await activeResponse.json()
          exam = activeResult.attempt
        }
        if (!active) return

        if (!exam) {
          setAttempt(null)
          return
        }
        setAttempt(exam)
        setSeconds(exam.remaining_seconds)
        setAnswers(Object.fromEntries(
          (exam.answers || []).map(answer => [answer.question, answer.selected_option]),
        ))
        const savedIndex = Number.isInteger(saved?.questionIndex) ? saved.questionIndex : 0
        setQuestionIndex(Math.min(savedIndex, Math.max(0, exam.questions.length - 1)))
        setResumed(!exam.completed)
        localStorage.setItem(examKey, JSON.stringify({
          attemptId: exam.id,
          questionIndex: Math.min(savedIndex, Math.max(0, exam.questions.length - 1)),
        }))
      } catch (loadError) {
        if (active) setError(loadError.message)
      } finally {
        if (active) setLoading(false)
      }
    }
    loadAttempt()
    return () => { active = false }
  }, [examKey, level, student?.internal_id])

  const submitAttempt = useCallback(async (automatic = false) => {
    if (!attempt || attempt.completed || submitting || !student?.internal_id) return
    if (!automatic && !window.confirm('Submit this examination now? You cannot change answers after submission.')) return
    setSubmitting(true)
    setError('')
    try {
      const response = await fetchApi(`/attempts/${attempt.id}/submit/`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          student_id: student.internal_id,
          answers: attempt.questions.map(question => ({
            question: question.id,
            selected_option: answers[question.id] || null,
          })),
        }),
      })
      const result = await response.json()
      if (!response.ok) throw new Error(result.detail || 'Could not submit this examination.')
      setAttempt(result)
      setSeconds(0)
      setResumed(false)
      localStorage.setItem(examKey, JSON.stringify({attemptId: result.id, questionIndex}))
    } catch (submitError) {
      setError(submitError.message)
    } finally {
      setSubmitting(false)
    }
  }, [answers, attempt, examKey, questionIndex, student?.internal_id, submitting])

  useEffect(() => {
    if (!attempt || attempt.completed || seconds === null) return undefined
    const timer = setTimeout(() => {
      if (seconds <= 0) submitAttempt(true)
      else setSeconds(remaining => Math.max(0, remaining - 1))
    }, seconds <= 0 ? 0 : 1000)
    return () => clearTimeout(timer)
  }, [attempt, seconds, submitAttempt])

  const startAttempt = async () => {
    if (!student?.internal_id) {
      navigate('/register')
      return
    }
    setLoading(true)
    setError('')
    try {
      const response = await fetchApi('/attempts/start/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          student_id: student.internal_id,
          hsk_level: level,
          syllabus: '3.0',
        }),
      })
      const exam = await response.json()
      if (!response.ok) throw new Error(exam.detail || 'Could not start this examination.')
      setAttempt(exam)
      setAnswers(Object.fromEntries((exam.answers || []).map(answer => [answer.question, answer.selected_option])))
      setQuestionIndex(0)
      setSeconds(exam.remaining_seconds)
      setResumed(false)
      localStorage.setItem(examKey, JSON.stringify({attemptId: exam.id, questionIndex: 0}))
    } catch (startError) {
      setError(startError.message)
    } finally {
      setLoading(false)
    }
  }

  const saveAnswer = async optionId => {
    const question = attempt?.questions[questionIndex]
    if (!question || attempt.completed || savingAnswer) return
    setAnswers(previous => ({...previous, [question.id]: optionId}))
    setSavingAnswer(true)
    setError('')
    try {
      const response = await fetchApi(`/attempts/${attempt.id}/answers/`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          student_id: student.internal_id,
          answers: [{question: question.id, selected_option: optionId}],
        }),
      })
      const result = await response.json()
      if (response.status === 409 && result.completed) {
        setAttempt(result)
        setSeconds(0)
        return
      }
      if (!response.ok) throw new Error(result.detail || 'Could not save your answer.')
    } catch (saveError) {
      setError(saveError.message)
    } finally {
      setSavingAnswer(false)
    }
  }

  const goToQuestion = nextIndex => {
    const boundedIndex = Math.max(0, Math.min(nextIndex, attempt.questions.length - 1))
    setQuestionIndex(boundedIndex)
    localStorage.setItem(examKey, JSON.stringify({attemptId: attempt.id, questionIndex: boundedIndex}))
  }

  const startNewAttempt = () => {
    localStorage.removeItem(examKey)
    setAttempt(null)
    setAnswers({})
    setQuestionIndex(0)
    setSeconds(null)
    setResumed(false)
  }

  const time = seconds === null
    ? '--:--'
    : `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`
  const currentQuestion = attempt?.questions[questionIndex]
  const answerReview = attempt?.completed
    ? Object.fromEntries(attempt.answers.map(answer => [answer.question, answer]))
    : {}
  const playQuestionAudio = () => {
    if (!currentQuestion?.audio_url) return
    stopPronunciationAudio()
    activePronunciationAudio = new Audio(currentQuestion.audio_url)
    activePronunciationAudio.play().catch(() => setError('Question audio could not be played.'))
  }

  return <main className="content-page">
    {loading ? <div className="loading">Loading examination...</div> : error && !attempt ? <section className="exam-intro"><p className="progress-error" role="alert">{error}</p></section> :
      attempt?.completed ? <section className="exam-results">
        <span className="eyebrow">EXAMINATION RESULTS</span>
        <h1>{level} Practice Simulation</h1>
        <div className="exam-result-summary">
          <div><small>Scaled score</small><strong>{attempt.score} / {attempt.maximum_score}</strong></div>
          <div><small>Correct</small><strong>{attempt.correct_count}</strong></div>
          <div><small>Incorrect</small><strong>{attempt.incorrect_count}</strong></div>
          <div><small>Unanswered</small><strong>{attempt.unanswered_count}</strong></div>
        </div>
        {attempt.is_full_length
          ? <p className={attempt.passed ? 'exam-pass' : 'exam-fail'}>{attempt.passed ? 'Pass' : 'Not passed'} · {attempt.passing_score} required</p>
          : <p className="resume-notice">This was a shortened practice simulation ({attempt.total_questions} of {attempt.required_question_count} target questions); it is not an official-length exam and does not determine an official pass or fail.</p>}
        <h2 className="dashboard-title">Answer review</h2>
        <div className="exam-review-list">{attempt.questions.map((question, itemIndex) => {
          const review = answerReview[question.id]
          return <article className="exam-review-item" key={question.id}>
            <div className="exam-review-heading"><b>Question {itemIndex + 1}</b><span className={review?.is_correct ? 'exam-pass' : 'exam-fail'}>{review?.is_correct ? 'Correct' : review?.selected_option ? 'Incorrect' : 'Unanswered'}</span></div>
            <h3>{question.prompt}</h3>
            {review?.pinyin && <p className="pinyin">{review.pinyin}</p>}
            <p>Your answer: {review?.selected_text || 'No answer'}</p>
            <p>Correct answer: {review?.correct_text || 'Not available'}</p>
            <small>{review?.explanation}</small>
          </article>
        })}</div>
        <button className="button primary" onClick={startNewAttempt}>Start another practice simulation</button>
      </section> :
      attempt ? <section className="exam-running">
        <header className="exam-live-header">
          <div><span className="eyebrow">{level} · HSK {attempt.syllabus}</span><h1>Practice simulation</h1></div>
          <div className="exam-clock"><Clock3/><strong>{time}</strong><small>Time remaining</small></div>
        </header>
        {resumed && <p className="resume-notice" role="status">Your examination was restored. Continue where you left off.</p>}
        {!attempt.is_full_length && <p className="exam-bank-warning">Short practice simulation: {attempt.total_questions} verified questions are available; {attempt.required_question_count} would be needed for the full-length format.</p>}
        {error && <p className="progress-error" role="alert">{error}</p>}
        <div className="exam-layout">
          <section className="question-card">
            <div className="question-category">Question {questionIndex + 1} of {attempt.total_questions} · {currentQuestion.category}</div>
            <h2>{currentQuestion.prompt}</h2>
            {currentQuestion.audio_url && <button className="pronounce" onClick={playQuestionAudio}><Volume2/>Play question audio</button>}
            <p className="answer-instruction">Select one answer. Your answer is saved as you go.</p>
            <div className="options">{currentQuestion.options.map(option => <button
              key={option.id}
              className={answers[currentQuestion.id] === option.id ? 'option selected' : 'option'}
              onClick={() => saveAnswer(option.id)}
              disabled={savingAnswer}
            ><span>{option.label}</span>{option.text}</button>)}</div>
            <div className="question-actions">
              <button className="button secondary" disabled={questionIndex === 0} onClick={() => goToQuestion(questionIndex - 1)}><ChevronLeft/>Previous</button>
              {questionIndex < attempt.total_questions - 1
                ? <button className="button primary" onClick={() => goToQuestion(questionIndex + 1)}>Next<ChevronRight/></button>
                : <button className="button primary" onClick={() => submitAttempt(false)} disabled={submitting}>{submitting ? 'Submitting…' : 'Submit examination'}</button>}
            </div>
            {savingAnswer && <p className="pronunciation-status" role="status">Saving answer…</p>}
          </section>
          <aside className="question-nav"><h3>Questions</h3><div>{attempt.questions.map((question, itemIndex) => <button
            key={question.id}
            className={`${itemIndex === questionIndex ? 'active' : ''} ${answers[question.id] ? 'answered' : ''}`}
            onClick={() => goToQuestion(itemIndex)}
            aria-label={`Question ${itemIndex + 1}${answers[question.id] ? ', answered' : ', unanswered'}`}
          >{itemIndex + 1}</button>)}</div><p>{Object.keys(answers).filter(questionId => answers[questionId]).length} answered</p></aside>
        </div>
      </section> :
      <section className="exam-intro">
        <span className="eyebrow">HSK 3.0 PRACTICE SIMULATION</span>
        <h1>{level} Examination Practice</h1>
        <div className="exam-facts">
          <div><Clock3/><strong>{level === 'HSK1' ? 35 : 55} minutes</strong><small>Timer enforced by the server</small></div>
          <div><BookOpen/><strong>{questionBankCount} questions available</strong><small>{level === 'HSK1' ? '40 target questions' : '60 target questions'}</small></div>
          <div><Trophy/><strong>{level === 'HSK1' ? 120 : 180} / {level === 'HSK1' ? 200 : 300}</strong><small>HSK 3.0 full-length threshold</small></div>
        </div>
        {questionBankCount > 0 && questionBankCount < (level === 'HSK1' ? 40 : 60) && <p className="exam-bank-warning">The current verified bank has {questionBankCount} questions, so this is a shortened practice simulation, not a full-length HSK exam.</p>}
        {!student?.internal_id && <p className="resume-notice">Register as a student before starting so your timed attempt can be saved.</p>}
        {error && <p className="progress-error" role="alert">{error}</p>}
        <button className="button primary" onClick={startAttempt} disabled={questionBankCount === 0}>{student?.internal_id ? 'Start examination' : 'Register to start'}</button>
      </section>}
  </main>
}

function Results() {
  const student = useMemo(() => JSON.parse(localStorage.getItem('hsk_student') || 'null'), [])
  const [progress, setProgress] = useState(() => student?.internal_id ? null : {
    quiz_attempts: 0,
    questions_attempted: 0,
    correct_answers: 0,
    average_score: 0,
    category_stats: {},
  })
  const [error, setError] = useState('')
  useEffect(() => {
    if (!student?.internal_id) return undefined
    fetchApi(`/students/${student.internal_id}/progress/`)
      .then(response => {
        if (!response.ok) throw new Error('Could not load saved results.')
        return response.json()
      })
      .then(setProgress)
      .catch(loadError => setError(loadError.message))
  }, [student?.internal_id])
  return <main className="content-page">
    <div className="page-heading"><div><span>MY RESULTS</span><h1>Practice performance</h1></div></div>
    {error && <p className="progress-error" role="alert">{error}</p>}
    {!progress ? <div className="loading">Loading saved results...</div> : <>
      {progress.quiz_attempts === 0 && <p className="resume-notice">No quiz results yet. Your results will appear here after you complete and submit a quiz.</p>}
      <div className="result-grid">
        <article className="result-card"><span>Average quiz score</span><h2>{progress.average_score}%</h2><p>{progress.quiz_attempts} completed quizzes</p></article>
        <article className="result-card"><span>Questions attempted</span><h2>{progress.questions_attempted}</h2><p>{progress.correct_answers} answered correctly</p></article>
        <article className="result-card"><span>Overall accuracy</span><h2>{progress.questions_attempted ? Math.round(progress.correct_answers * 100 / progress.questions_attempted) : 0}%</h2><p>Based on submitted answers</p></article>
      </div>
      <h2 className="dashboard-title">Performance by category</h2>
      {Object.keys(progress.category_stats || {}).length
        ? <div className="result-grid">{Object.entries(progress.category_stats).map(([category, stats]) => <article className="result-card" key={category}><span>{category.replaceAll('_', ' ')}</span><h2>{stats.accuracy}%</h2><p>{stats.correct} correct of {stats.attempted}</p></article>)}</div>
        : <p className="empty compact">Category results will appear after your first submitted quiz.</p>}
    </>}
  </main>
}

function AppShell() {
  const [student,setStudent]=useState(()=>JSON.parse(localStorage.getItem('hsk_student')||'null'))
  useEffect(()=>{
    const syncStudent = () => setStudent(JSON.parse(localStorage.getItem('hsk_student')||'null'))
    window.addEventListener('hsk-student-updated', syncStudent)
    window.addEventListener('storage', syncStudent)
    return () => {
      window.removeEventListener('hsk-student-updated', syncStudent)
      window.removeEventListener('storage', syncStudent)
    }
  },[])
  return <BrowserRouter><Header student={student}/><Routes><Route path="/" element={<Landing/>}/><Route path="/register" element={<Register/>}/><Route path="/dashboard" element={<Dashboard/>}/><Route path="/quiz/:level" element={<QuizRoute/>}/><Route path="/vocabulary" element={<Vocabulary/>}/><Route path="/mock/:level" element={<MockExamRoute/>}/><Route path="/results" element={<Results/>}/></Routes></BrowserRouter>
}

export default AppShell
