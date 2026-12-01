import { RootProvider } from 'fumadocs-ui/provider/next';
import './global.css';
import '../components/progressive-blur.css';
import '../components/footer.css';
import Footer from '../components/sections/Footer';
import 'katex/dist/katex.min.css';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL || 'http://localhost:3000'),
  title: { default: 'AI Search Measurement: An open framework', template: '%s | AI Search Measurement' },
  description: 'Make AI search an investable channel. An open, working framework for topic mapping, prompt volume, and AI Search Impressions.',
  // This repository is a reading copy of the docs. The published docs live on the main site, so keep this copy out of search engines.
  robots: { index: false, follow: false },
};

export default function Layout({ children }: LayoutProps<'/'>) {
  return (
    <html lang="en" data-scroll-behavior="smooth" suppressHydrationWarning>
      <body className="flex flex-col min-h-screen">
        <a href="#main-content" className="skip-link">Skip to content</a>
        <RootProvider theme={{ defaultTheme: 'dark', enableSystem: false, storageKey: 'asms-docs-theme' }}>
          {children}
          <Footer />
        </RootProvider>
      </body>
    </html>
  );
}
