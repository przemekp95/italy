import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

const revision = process.env.GITHUB_SHA ?? 'local';

export default defineConfig({
  base: '/italy/',
  define: {
    __BUILD_SHA__: JSON.stringify(revision),
  },
  plugins: [
    react(),
    {
      name: 'build-revision',
      transformIndexHtml: () => [
        {
          tag: 'meta',
          attrs: { name: 'build-revision', content: revision },
          injectTo: 'head',
        },
      ],
    },
  ],
});
