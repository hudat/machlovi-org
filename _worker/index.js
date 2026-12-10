// Send http://, www.machulu.com and machlovi.org (old address) to https://machulu.com,
// keeping the path; serve everything else from static assets.
const CANONICAL = "machulu.com";
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname !== CANONICAL || url.protocol === "http:") {
      url.hostname = CANONICAL;
      url.protocol = "https:";
      url.port = "";
      return Response.redirect(url.toString(), 301);
    }
    return env.ASSETS.fetch(request);
  },
};
