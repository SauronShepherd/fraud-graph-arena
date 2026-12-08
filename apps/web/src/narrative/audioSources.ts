export const AUDIO_SOURCES: Record<string, string> = {
  "menu-selection": "/assets/audio/00-the-alibi-that-blinked.mp3",
  "radio-case-open": "/assets/audio/05-the-witness-wore-plaid.mp3",
  "radio-case-close": "/assets/audio/35-a-motive-in-three-easy-payments.mp3",
  "other-navigation-theme": "/assets/audio/60-navigation-theme.mp3",
  "case-open-p1": "/assets/audio/61-case-open-p1.mp3",
  "case-close-p1": "/assets/audio/62-case-close-p1.mp3",
  "case-open-p2": "/assets/audio/63-case-open-p2.mp3",
  "case-close-p2": "/assets/audio/64-case-close-p2.mp3",
};

export function audioSource(assetId: string): string | null {
  return AUDIO_SOURCES[assetId] ?? null;
}
