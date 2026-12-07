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
  "menu-selection": "/assets/legacy/audio/00-the-alibi-that-blinked.mp3",
  "radio-case-open": "/assets/legacy/audio/05-the-witness-wore-plaid.mp3",
  "radio-case-close": "/assets/legacy/audio/35-a-motive-in-three-easy-payments.mp3",
  "other-navigation-theme": "/assets/legacy/audio/60-navigation-theme.mp3",
  "case-open-p1": "/assets/legacy/audio/61-case-open-p1.mp3",
  "case-close-p1": "/assets/legacy/audio/62-case-close-p1.mp3",
  "case-open-p2": "/assets/legacy/audio/63-case-open-p2.mp3",
  "case-close-p2": "/assets/legacy/audio/64-case-close-p2.mp3",
};

export function legacyAudioSource(assetId: string): string | null {
  return LEGACY_AUDIO_SOURCES[assetId] ?? null;
}
