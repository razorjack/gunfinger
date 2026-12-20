export const site = {
  name: "Gunfinger",
  repository: "https://github.com/razorjack/gunfinger",
  tagline:
    "Identify tracks in DJ mixes using your own music files. Run Gunfinger locally on macOS or Linux.",
} as const;

export const navigation = [
  { href: "/how-it-works/", label: "How it works" },
  { href: "/research/", label: "Research" },
  { href: "/material/", label: "Material" },
  { href: "/use/", label: "Usage" },
  { href: "/why/", label: "Why" },
] as const;
