import type { Metadata } from "next";
import ExploreChat from "./ExploreChat";

export const metadata: Metadata = {
  title: "Explore the archive — Last Broadcast",
  description: "Ask questions about Bhopal's history and explore the sources behind each answer.",
};

export default function ExplorePage() {
  return <main className="explore-page">
    <header className="topbar">
      <a className="brand" href="/"><span className="brand-mark">LB</span><span>LAST BROADCAST<small>BHOPAL · VOICES ACROSS TIME</small></span></a>
      <nav><a href="/">Home</a><a className="listen" href="/explore">History explorer <span>↗</span></a></nav>
    </header>
    <section className="explore-shell">
      <div className="explore-heading">
        <span className="section-kicker">A SOURCE-LED HISTORY EXPLORER</span>
        <h1>Ask the archive.</h1>
        <p>Explore history through reviewed sources. Answers include links to the passages they draw from.</p>
      </div>
      <ExploreChat />
    </section>
    <footer><a className="brand" href="/"><span className="brand-mark">LB</span><span>LAST BROADCAST<small>BHOPAL · VOICES ACROSS TIME</small></span></a><a className="text-link" href="/">Back to the archive <span>↗</span></a></footer>
  </main>;
}
