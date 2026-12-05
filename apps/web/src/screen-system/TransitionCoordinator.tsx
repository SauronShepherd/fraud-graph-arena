import { useEffect, useRef, useState } from "react";
import { effectPlan } from "./effects";
import type { TransitionPlan } from "./contracts";

export function TransitionCoordinator({ plan, onComplete }: { plan: TransitionPlan | null; onComplete: (completedPlan: TransitionPlan) => void }) {
  const [active, setActive] = useState(false);
  const pendingRef = useRef<PendingTransition | null>(null);
  const resolvedLocation = parseLocation(location.pathname, location.search, screenDefinitions);
  const currentScreenRef = useRef(resolvedLocation.screen);
  const currentIdentityRef = useRef("");
  const routeTokenRef = useRef(0);
  const currentContext = Object.fromEntries(Object.entries(resolvedLocation.context).filter(([key]) => key !== "page"));
  const currentIdentity = `${resolvedLocation.screen}:${JSON.stringify(currentContext)}`;
  if (currentIdentityRef.current !== currentIdentity) {
    if (currentIdentityRef.current) routeTokenRef.current += 1;
    currentIdentityRef.current = currentIdentity;
  }
  currentScreenRef.current = resolvedLocation.screen;
  const captureToken = () => routeTokenRef.current;
  const request = (plan: TransitionPlan, sourceToken = routeTokenRef.current) => {
    const target = screenDefinitions.get(plan.target);
    if (sourceToken !== routeTokenRef.current || pendingRef.current || currentScreenRef.current !== plan.source || !target || target.route.mode !== "PUBLIC" || !target.route.pattern) return false;
    const queued = { plan, sourceToken };
    pendingRef.current = queued;
    setPending(queued);
    return true;
  };
  useEffect(() => {
    if (!plan) return;
    const duration = effectPlan(plan.effect, window.matchMedia?.("(prefers-reduced-motion: reduce)").matches).durationMs;
    setActive(true);
    const timer = window.setTimeout(() => { setActive(false); onComplete(plan); }, duration);
    return () => window.clearTimeout(timer);
  }, [onComplete, plan]);
  return active ? <div className="screen-transition-overlay" data-transition-effect={plan?.effect} aria-hidden="true" /> : null;
}
