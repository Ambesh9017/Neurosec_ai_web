import { Html, Head, Main, NextScript } from 'next/document';

export default function Document() {
  return (
    <Html lang="en">
      <Head>
        <meta charSet="utf-8" />
        <meta name="description" content="NeuroSec AI - Hybrid Cyber Incident Response + Neuro-Adaptive Insider Threat Detection" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>
      <body className="bg-dark-bg text-slate-100">
        <Main />
        <NextScript />
      </body>
    </Html>
  );
}
