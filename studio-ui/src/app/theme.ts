export type Theme = 'light' | 'dark' | 'system';
export const themeColors = { primary: '#2b6fff', background: '#eef1f8', foreground: '#161a26' } as const;
export function resolveTheme(theme: Theme, darkPreferred = false): 'light' | 'dark' {
  return theme === 'system' ? (darkPreferred ? 'dark' : 'light') : theme;
}
