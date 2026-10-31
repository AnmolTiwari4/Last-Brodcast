const collections = [
  ["01", "The City of Begums", "Women who shaped Bhopal's history", "begums"],
  ["02", "The Making of Bhopal", "A city shaped across generations", "making"],
  ["03", "A City Around Its Lakes", "Life gathered at the water's edge", "lakes"],
  ["04", "The Year Bhopal Changed", "Memory, rupture, and what followed", "year"],
  ["05", "December 1984: The Stories That Remain", "Listening with care to the stories that endure", "december"],
];

export default function Home() {
  return <main>
    <header className="topbar"><a className="brand" href="#top"><span className="brand-mark">LB</span><span>LAST BROADCAST<small>BHOPAL · VOICES ACROSS TIME</small></span></a><nav><a href="#collections">Collections</a><a href="#about">About the archive</a><a className="listen" href="#listen">Listen to a story <span>↗</span></a></nav></header>
    <section className="hero" id="top"><div className="hero-image"/><div className="hero-content"><p className="eyebrow">A LIVING ARCHIVE · BHOPAL, INDIA</p><h1>Every city has<br/>more than one <i>story.</i></h1><p className="intro">Discover the histories, memories, and voices that make Bhopal what it is.</p><a className="button" href="#collections">Explore the archive <span>↓</span></a></div><div className="hero-caption">BHOPAL · MADHYA PRADESH <span>23°15′N 77°25′E</span></div><div className="hero-index">01 / 05</div></section>
    <section className="manifesto" id="about"><span className="section-kicker">THE ARCHIVE</span><p>History lives in the places we remember, the stories we inherit, and the voices we choose to hear.</p><span className="rule"/></section>
    <section className="collections" id="collections"><div className="section-head"><div><span className="section-kicker">EXPLORE BHOPAL</span><h2>Stories across time</h2></div><a href="#collections" className="text-link">View all collections <span>↗</span></a></div><div className="collection-grid">{collections.map(([n,title,desc,style])=><a className={`collection-card ${style}`} href="#collections" key={n}><div className="card-art"><span>{n}</span><span className="card-arrow">↗</span></div><div className="card-copy"><span className="section-kicker">COLLECTION {n}</span><h3>{title}</h3><p>{desc}</p></div></a>)}</div></section>
    <section className="listen-band" id="listen"><div><span className="section-kicker">THE SOUND ARCHIVE</span><h2>History is also<br/><i>something you hear.</i></h2></div><a className="button" href="#listen">Enter the audio archive <span>↗</span></a></section>
    <footer><a className="brand" href="#top"><span className="brand-mark">LB</span><span>LAST BROADCAST<small>BHOPAL · VOICES ACROSS TIME</small></span></a><span>Made to remember. Built to listen.</span><span>© 2026 LAST BROADCAST</span></footer>
  </main>;
}
