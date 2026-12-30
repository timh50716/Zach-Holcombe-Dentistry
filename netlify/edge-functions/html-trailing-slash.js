// Netlify treats /about.html and /about.html/ as the same path in redirect
// rules, so a toml 301 between them would loop. Edge functions see the
// original pathname and can send the trailing-slash .html URL to the
// canonical .html file with a single 301.
export default async (request) => {
  const url = new URL(request.url);
  if (url.pathname === "/index.html/") {
    url.pathname = "/";
    return Response.redirect(url.toString(), 301);
  }
  if (url.pathname.endsWith(".html/")) {
    url.pathname = url.pathname.slice(0, -1);
    return Response.redirect(url.toString(), 301);
  }
};

export const config = { path: "/*" };
