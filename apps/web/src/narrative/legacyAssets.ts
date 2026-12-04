export const LEGACY_SELECTION_ART = {
  path: "/assets/legacy/selection/SELECT_PATH.png",
  cases: {
    DETECTIVE_ACADEMY: "/assets/legacy/selection/SELECT_CASE_ACADEMY.png",
    PUPPY: "/assets/legacy/selection/SELECT_CASE_PUPPY.png",
    ADULT_DOG: "/assets/legacy/selection/SELECT_CASE_ADULT.png",
    SENIOR_DOG: "/assets/legacy/selection/SELECT_CASE_SENIOR.png",
  },
} as const;

export const LEGACY_AUDIO_SOURCES: Record<string, string> = {
  "legacy-navigation-theme": "/assets/legacy/audio/legacy-navigation-theme.mp3",
  "legacy-p1-opening": "/assets/legacy/audio/legacy-p1-opening.mp3",
  "legacy-p1-closing": "/assets/legacy/audio/legacy-p1-closing.mp3",
  "legacy-p2-opening": "/assets/legacy/audio/legacy-p2-opening.mp3",
  "legacy-p2-closing": "/assets/legacy/audio/legacy-p2-closing.mp3",
};

export function legacyAudioSource(assetId: string): string | null {
  return LEGACY_AUDIO_SOURCES[assetId] ?? null;
}
