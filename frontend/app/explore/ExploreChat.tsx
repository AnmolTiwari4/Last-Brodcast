"use client";

import { FormEvent, useRef, useState } from "react";

type Passage = { title: string; url: string; text: string };
type Turn = { role: "user" | "assistant"; text: string; passages?: Passage[] };

const NO_ANSWER = "I don't know based on the available sources.";

export default function ExploreChat() {
  const [city, setCity] = useState("bhopal");
  const [question, setQuestion] = useState("");
  const [turns, setTurns] = useState<Turn[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const transcriptRef = useRef<HTMLElement>(null);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const submittedQuestion = question.trim();
    if (!submittedQuestion || busy) return;

    setQuestion("");
    setError("");
    setTurns((current) => [...current, { role: "user", text: submittedQuestion }]);
    setBusy(true);
    try {
      const response = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: submittedQuestion, city: city.trim() }),
      });
      const result: unknown = await response.json();
      if (!response.ok || typeof result !== "object" || result === null) {
        const detail = typeof result === "object" && result !== null && "detail" in result
          ? String((result as { detail: unknown }).detail)
          : "The history service is temporarily unavailable";
        throw new Error(detail);
      }
      const answer = result as { answer?: unknown; passages?: unknown };
      if (typeof answer.answer !== "string" || !Array.isArray(answer.passages)) {
        throw new Error("The history service returned an unexpected response");
      }
      setTurns((current) => [...current, {
        role: "assistant",
        text: answer.answer as string,
        passages: answer.passages as Passage[],
      }]);
      requestAnimationFrame(() => transcriptRef.current?.scrollTo({ top: transcriptRef.current.scrollHeight, behavior: "smooth" }));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "The history service is temporarily unavailable");
    } finally {
      setBusy(false);
    }
  }

  return <section className="explore-chat" aria-label="Ask a question about the archive">
    <div className="chat-toolbar">
      <label htmlFor="explore-city">City</label>
      <input id="explore-city" value={city} onChange={(event) => setCity(event.target.value)} maxLength={120} />
      <span className="chat-status"><span className="status-dot" /> Source-grounded answers</span>
    </div>
    <section className="chat-transcript" ref={transcriptRef} aria-live="polite" aria-label="Conversation">
      {turns.length === 0 && <div className="chat-empty">
        <span className="empty-mark">LB</span>
        <h2>Begin with a question.</h2>
        <p>Answers are based on the archive's ingested passages. If a source doesn't support an answer, the explorer will say so.</p>
      </div>}
      {turns.map((turn, index) => <article className={`chat-turn ${turn.role}`} key={`${index}-${turn.role}`}>
        <span className="turn-label">{turn.role === "user" ? "YOUR QUESTION" : "FROM THE ARCHIVE"}</span>
        <p className="turn-text">{turn.text}</p>
        {turn.role === "assistant" && turn.passages && turn.passages.length > 0 && <div className="answer-sources">
          <span className="section-kicker">SOURCES</span>
          <ol>{turn.passages.map((passage, sourceIndex) => <li key={`${passage.url}-${sourceIndex}`}>
            <span className="source-number">[{sourceIndex + 1}]</span>
            <div><a href={passage.url} target="_blank" rel="noreferrer">{passage.title || passage.url}<span aria-hidden="true"> ↗</span></a><p>{passage.text}</p></div>
          </li>)}</ol>
        </div>}
      </article>)}
      {busy && <div className="chat-loading" role="status"><span className="status-dot" /> Searching passages and preparing a cited answer…</div>}
      {error && <p className="chat-error" role="alert">{error}</p>}
    </section>
    <form className="chat-form" onSubmit={submit}>
      <label className="sr-only" htmlFor="explore-question">Ask a question</label>
      <textarea id="explore-question" value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Ask about Bhopal's history…" maxLength={2000} rows={2} disabled={busy} />
      <div className="chat-form-bottom"><span>Answers are limited to retrieved archive passages.</span><button className="button" type="submit" disabled={busy || !question.trim() || !city.trim()}>Ask the archive <span aria-hidden="true">↗</span></button></div>
    </form>
    <p className="chat-note">{NO_ANSWER} is a valid answer when the available sources do not contain enough information.</p>
  </section>;
}
