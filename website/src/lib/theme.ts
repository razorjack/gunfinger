export type Theme = "light" | "dark";
/** What the reader picked. "system" is the absence of a choice: follow the system. */
export type ThemeSetting = Theme | "system";

const KEY = "gunfinger-theme";
// --background in tokens.css, so the browser's own chrome matches the page.
const THEME_COLOR: Record<Theme, string> = { dark: "#121110", light: "#f7f5f0" };

const darkQuery = (): MediaQueryList => window.matchMedia("(prefers-color-scheme: dark)");

const stored = (): string | null => {
  try {
    return localStorage.getItem(KEY);
  } catch {
    return null;
  }
};

export const currentTheme = (): Theme =>
  document.documentElement.classList.contains("dark") ? "dark" : "light";

const applyTheme = (theme: Theme): void => {
  const changed = currentTheme() !== theme;
  document.documentElement.classList.toggle("dark", theme === "dark");
  document.querySelector('meta[name="theme-color"]')?.setAttribute("content", THEME_COLOR[theme]);
  // Figures drawn on a canvas read the palette again.
  if (changed) document.dispatchEvent(new CustomEvent("themechange", { detail: theme }));
};

const resolve = (setting: ThemeSetting): Theme =>
  setting === "system" ? (darkQuery().matches ? "dark" : "light") : setting;

export const themeSetting = (): ThemeSetting => {
  const value = stored();
  return value === "dark" || value === "light" ? value : "system";
};

export const setTheme = (setting: ThemeSetting): void => {
  try {
    if (setting === "system") localStorage.removeItem(KEY);
    else localStorage.setItem(KEY, setting);
  } catch {
    // Without storage the choice lasts for this page.
  }
  applyTheme(resolve(setting));
};

export const initTheme = (): void => {
  applyTheme(resolve(themeSetting()));
  darkQuery().addEventListener("change", () => {
    if (themeSetting() === "system") applyTheme(resolve("system"));
  });
};

/** Calls `listener` now and whenever the theme changes; returns how to stop. */
export const onTheme = (listener: (theme: Theme) => void): (() => void) => {
  const handle = (): void => listener(currentTheme());
  document.addEventListener("themechange", handle);
  handle();
  return () => document.removeEventListener("themechange", handle);
};
