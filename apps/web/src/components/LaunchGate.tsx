interface LaunchGateProps {
  onEnter: () => void;
}

export function LaunchGate({ onEnter }: LaunchGateProps) {
  return (
    <div className="launch-gate" role="dialog" aria-modal="true" aria-labelledby="launch-gate-title">
      <button className="launch-gate__button" type="button" autoFocus onClick={onEnter} aria-describedby="launch-gate-hint">
        <img
          data-optional-asset="true"
          className="launch-gate__icon"
          src="/assets/launch/hercule-perrot-graph.png"
          alt="Hercule Perrot studies a connected fraud graph through a magnifying glass."
        />
        <span id="launch-gate-title" className="launch-gate__title">Fraud Graph Arena</span>
        <span id="launch-gate-hint" className="launch-gate__hint">Click Hercule to enter the case</span>
      </button>
    </div>
  );
}
