import nextVitals from 'eslint-config-next/core-web-vitals';

const config = [
  {
    ignores: ['.next/**', 'node_modules/**', 'out/**', 'next-env.d.ts'],
  },
  ...nextVitals,
  {
    rules: {
      // Pre-existing data-fetching and localStorage effects set state from an
      // effect on purpose. The rule is new in eslint-config-next 16 and the
      // migration is tracked separately; keep it visible without failing lint.
      'react-hooks/set-state-in-effect': 'warn',
    },
  },
];

export default config;
