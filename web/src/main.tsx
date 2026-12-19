/**
 * Entry: query client, router and the shell. Pages load as separate chunks.
 */

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { lazy, StrictMode, Suspense, type ReactNode } from "react";
import { createRoot } from "react-dom/client";
import { createBrowserRouter, RouterProvider } from "react-router";

import { Shell } from "./components/Shell";
import { Loading } from "./components/ui";
import "./index.css";

const Board = lazy(() => import("./pages/Board"));
const PlacePage = lazy(() => import("./pages/Place"));
const Measures = lazy(() => import("./pages/Measures"));
const Relations = lazy(() => import("./pages/Relations"));
const MapPage = lazy(() => import("./pages/MapPage"));
const Money = lazy(() => import("./pages/Money"));
const Basket = lazy(() => import("./pages/Basket"));
const Compare = lazy(() => import("./pages/Compare"));
const Lens = lazy(() => import("./pages/Lens"));
const Coverage = lazy(() => import("./pages/Coverage"));
const Methods = lazy(() => import("./pages/Methods"));

/**
 * Wrap a lazy page in a loading fallback.
 *
 * @param node - The page element.
 * @returns The suspended page.
 */
function page(node: ReactNode) {
  return <Suspense fallback={<Loading />}>{node}</Suspense>;
}

const router = createBrowserRouter([
  {
    path: "/",
    element: <Shell />,
    children: [
      { index: true, element: page(<Board />) },
      { path: "place/:id", element: page(<PlacePage />) },
      { path: "measures", element: page(<Measures />) },
      { path: "measures/:id", element: page(<Measures />) },
      { path: "relations", element: page(<Relations />) },
      { path: "map", element: page(<MapPage />) },
      { path: "money", element: page(<Money />) },
      { path: "basket", element: page(<Basket />) },
      { path: "compare", element: page(<Compare />) },
      { path: "lens", element: page(<Lens />) },
      { path: "coverage", element: page(<Coverage />) },
      { path: "methods", element: page(<Methods />) },
      { path: "methods/:slug", element: page(<Methods />) },
      { path: "*", element: <div className="state"><h2>No such page</h2><p>Use the sidebar, or press / to find a place.</p></div> },
    ],
  },
]);

const client = new QueryClient({ defaultOptions: { queries: { refetchOnWindowFocus: true, retry: 1 } } });

const root = document.getElementById("root");
if (!root) throw new Error("Root element #root is missing");
createRoot(root).render(
  <StrictMode>
    <QueryClientProvider client={client}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  </StrictMode>,
);
