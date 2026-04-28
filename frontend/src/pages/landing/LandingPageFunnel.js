/**
 * LandingPageFunnel.js
 * Main wrapper component for landing page routes
 * Provides context and routing within the landing page funnel
 */
import React, { Suspense, lazy } from 'react';
import { Routes, Route, useParams } from 'react-router-dom';
import { LandingPageProvider } from './LandingPageContext';
import DelayedLoader from '../../components/DelayedLoader';

// Lazy load funnel pages
const LandingHero = lazy(() => import('./LandingHero'));
const LandingProductPage = lazy(() => import('./LandingProductPage'));
const LandingOrderSuccess = lazy(() => import('./LandingOrderSuccess'));

// Loading spinner (delayed — skips flash for fast chunk loads)
const PageLoader = () => <DelayedLoader delay={280} />;

function LandingPageFunnel() {
  const { slug } = useParams();

  return (
    <LandingPageProvider slug={slug}>
      <Suspense fallback={<PageLoader />}>
        <Routes>
          {/* Landing Hero - /{slug} */}
          <Route index element={<LandingHero />} />
          
          {/* Product Page - /{slug}/product */}
          <Route path="product" element={<LandingProductPage />} />
          
          {/* Order Success - /{slug}/order-success/:orderId */}
          <Route path="order-success/:orderId" element={<LandingOrderSuccess />} />
        </Routes>
      </Suspense>
    </LandingPageProvider>
  );
}

export default LandingPageFunnel;
