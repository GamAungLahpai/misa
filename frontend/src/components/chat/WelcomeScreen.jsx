import { ArrowUpRight, BookOpen, Compass, GraduationCap } from 'lucide-react'

const suggestions = [
  { Icon: BookOpen, label: 'Understand a course', detail: 'Find the connections', question: 'How does Neural Networks build on other courses?' },
  { Icon: GraduationCap, label: 'Prepare for your studies', detail: 'Start with a clear plan', question: 'How should I prepare for Neural Networks?' },
  { Icon: Compass, label: 'Explore a career path', detail: 'Connect learning to work', question: 'Which skills should I focus on to become a machine learning engineer?' },
]

export default function WelcomeScreen({ onSuggestion }) {
  return (
    <section className="welcome" aria-labelledby="welcome-title">
      <div className="welcome-eyebrow"><span className="brand-dot" /> A little guidance. A clearer direction.</div>
      <h1 id="welcome-title">What would you like<br className="desktop-break" /> to explore today?</h1>
      <p className="welcome-description">Make sense of your courses, prepare for what’s next,<br className="desktop-break" /> and find your own way forward.</p>
      <div className="suggestions">
        {suggestions.map(({ Icon, label, detail, question }) => (
          <button key={label} onClick={() => onSuggestion(question)}>
            <Icon size={20} strokeWidth={1.5} aria-hidden="true" />
            <span className="suggestion-label">{label}</span>
            <span className="suggestion-detail">{detail}</span>
            <ArrowUpRight className="suggestion-arrow" size={15} aria-hidden="true" />
          </button>
        ))}
      </div>
    </section>
  )
}
