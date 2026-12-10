// Send http:// and www.machlovi.org to https://machlovi.org; serve everything else from static assets.
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === "www.machlovi.org" || url.protocol === "http:") {
      url.hostname = "machlovi.org";
      url.protocol = "https:";
      return Response.redirect(url.toString(), 301);
    }
    return env.ASSETS.fetch(request);
  },
};
