export type Theme = 'light' | 'dark' | 'system';
export const themeColors = { primary: '#5b5bd6', background: '#f6f7fb', foreground: '#202124' } as const;
export function resolveTheme(theme: Theme, darkPreferred = false): 'light' | 'dark' {
  return theme === 'system' ? (darkPreferred ? 'dark' : 'light') : theme;
}
