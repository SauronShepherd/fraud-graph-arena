import galleryHtml from "../../../../docs/iteration-06/examples/gallery.html?raw";

interface Props {
  open: boolean;
  onClose: () => void;
}

/** Full-screen copy of the exact FGA-06 qualification gallery used by the article. */
export function ArticleGraphLab({ open, onClose }: Props) {
  if (!open) return null;
  return (
    <div className="article-graph-lab-overlay" role="dialog" aria-modal="true" aria-labelledby="article-graph-lab-title">
      <div className="article-graph-lab-overlay__bar">
        <div>
          <p className="eyebrow">FGA-06 · graph engine gallery</p>
          <h2 id="article-graph-lab-title">The graph from the article</h2>
        </div>
        <button className="button secondary" type="button" onClick={onClose}>Close article graph</button>
      </div>
      <iframe className="article-graph-lab-overlay__frame" title="FGA-06 article graph engine gallery" srcDoc={galleryHtml} sandbox="allow-scripts" />
    </div>
  );
}
