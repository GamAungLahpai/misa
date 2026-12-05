export default function WelcomeScreen() {
  return (
    <section className="welcome" aria-labelledby="welcome-title">
      <div className="welcome-eyebrow">
        Metropolia Intelligent Senior Assistant
      </div>

      <h1 id="welcome-title">
        Welcome to MISA
      </h1>

      <p className="welcome-description">
        Here to help you navigate your studies, learn more effectively,
        <br className="desktop-break" />
        {' '}and make the most of your time at Metropolia.
      </p>
    </section>
  )
}