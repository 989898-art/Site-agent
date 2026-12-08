# Site Agent

An AI agent that builds simple websites for small businesses.

Describe a business in plain English, and the agent writes a clean,
mobile-friendly website for it. It asks your permission before it
creates any file or runs any command.

## How to run it

1. Install Python and run: pip install anthropic
2. Get an API key from console.anthropic.com
3. Set the key as an environment variable named ANTHROPIC_API_KEY
4. In an empty folder with agent.py, run:

python agent.py “Make a website for a small bakery called Sunrise Bakes that sells bread, cakes and coffee”

5. Type y to approve each file. Then open index.html to see your site.

## Demo

Example site built with SiteBaker: [Cafe demo](https://989898-art.github.io/Cafe-demo/)

## Safety

The agent can only touch files inside the folder you run it from, and it
stops after 25 steps.

Never share your API key or upload it to GitHub.
