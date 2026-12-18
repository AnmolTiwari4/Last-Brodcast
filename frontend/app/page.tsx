import { API_BASE_URL } from "./lib/api";

export const dynamic = "force-dynamic";

type Collection = {
  slug: string;
  title: string;
  description: string;
};

const collectionOrder = [
  "city-of-begums",
  "making-of-bhopal",
  "city-around-lakes",
  "year-bhopal-changed",
  "december-1984",
];

const collectionStyles: Record<string, string> = {
  "city-of-begums": "begums",
  "making-of-bhopal": "making",
  "city-around-lakes": "lakes",
  "year-bhopal-changed": "year",
  "december-1984": "december",
};

function isCollection(value: unknown): value is Collection {
  if (typeof value !== "object" || value === null) return false;
  const collection = value as Record<string, unknown>;
  return typeof collection.slug === "string"
    && typeof collection.title === "string"
    && typeof collection.description === "string";
}

async function loadCollections(): Promise<{ collections: Collection[]; unavailable: boolean }> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/collections`, { cache: "no-store" });
    if (!response.ok) throw new Error(`Collections API returned ${response.status}`);

    const data: unknown = await response.json();
    if (!Array.isArray(data) || !data.every(isCollection)) {
      throw new Error("Collections API returned an invalid response");
    }

    return {
      collections: data.sort((a, b) => {
        const aOrder = collectionOrder.indexOf(a.slug);
        const bOrder = collectionOrder.indexOf(b.slug);
        return (aOrder === -1 ? collectionOrder.length : aOrder)
          - (bOrder === -1 ? collectionOrder.length : bOrder);
      }),
      unavailable: false,
    };
  } catch (error) {
    console.error("Unable to load collections from the API", error);
    return { collections: [], unavailable: true };
  }
}

export default async function Home() {
  const { collections, unavailable } = await loadCollections();

  return <main>
    <header className="topbar"><a className="brand" href="#top"><span className="brand-mark">LB</span><span>LAST BROADCAST<small>BHOPAL · VOICES ACROSS TIME</small></span></a><nav><a href="#collections">Collections</a><a href="#about">About the archive</a><a className="listen" href="#listen">Listen to a story <span>↗</span></a></nav></header>
    <section className="hero" id="top"><div className="hero-image"/><div className="hero-content"><p className="eyebrow">A LIVING ARCHIVE · BHOPAL, INDIA</p><h1>Every city has<br/>more than one <i>story.</i></h1><p className="intro">Discover the histories, memories, and voices that make Bhopal what it is.</p><a className="button" href="#collections">Explore the archive <span>↓</span></a></div><div className="hero-caption">BHOPAL · MADHYA PRADESH <span>23°15′N 77°25′E</span></div><div className="hero-index">01 / 05</div></section>
    <section className="manifesto" id="about"><span className="section-kicker">THE ARCHIVE</span><p>History lives in the places we remember, the stories we inherit, and the voices we choose to hear.</p><span className="rule"/></section>
    <section className="collections" id="collections"><div className="section-head"><div><span className="section-kicker">EXPLORE BHOPAL</span><h2>Stories across time</h2></div><a href="#collections" className="text-link">View all collections <span>↗</span></a></div>{unavailable ? <p role="status">Collections are temporarily unavailable. Please try again later.</p> : <div className="collection-grid">{collections.map((collection,index)=>{const number=String(index+1).padStart(2,"0");return <a className={`collection-card ${collectionStyles[collection.slug] ?? ""}`} href="#collections" key={collection.slug}><div className="card-art"><span>{number}</span><span className="card-arrow">↗</span></div><div className="card-copy"><span className="section-kicker">COLLECTION {number}</span><h3>{collection.title}</h3><p>{collection.description}</p></div></a>})}</div>}</section>
    <section className="listen-band" id="listen"><div><span className="section-kicker">THE SOUND ARCHIVE</span><h2>History is also<br/><i>something you hear.</i></h2></div><a className="button" href="#listen">Enter the audio archive <span>↗</span></a></section>
    <footer><a className="brand" href="#top"><span className="brand-mark">LB</span><span>LAST BROADCAST<small>BHOPAL · VOICES ACROSS TIME</small></span></a><span>Made to remember. Built to listen.</span><span>© 2026 LAST BROADCAST</span></footer>
  </main>;
}
