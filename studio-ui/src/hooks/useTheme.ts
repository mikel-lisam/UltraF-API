import { useContext, useEffect } from 'react';
import { ThemeContext } from '../app/providers';
import { resolveTheme } from '../app/theme';

export function useTheme() {
  const value = useContext(ThemeContext);
  useEffect(() => {
    const dark = value.theme === 'dark' || (value.theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches);
    document.documentElement.dataset.theme = resolveTheme(value.theme, dark);
  }, [value.theme]);
  return value;
}
