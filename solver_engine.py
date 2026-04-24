import os
import json
import asyncio
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class LogicEngine:
    def __init__(self, api_key):
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )
        self.memo = {}
        self.nodes_explored = 0
        self.memo_hits = 0

    async def get_thoughts(self, context, prompt):
        """Calls OpenRouter to generate thoughts or branches."""
        try:
            response = self.client.chat.completions.create(
                model="google/gemini-flash-1.5",
                messages=[
                    {"role": "system", "content": "You are a recursive logic engine. Break down problems into all possible permutations, sub-cases, and strategic paths. Use DP logic to identify similar sub-problems."},
                    {"role": "user", "content": f"Context: {context}\n\nTask: {prompt}"}
                ],
                response_format={"type": "json_object"} if "JSON" in prompt else None
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {str(e)}"

    async def deep_dive(self, problem, depth=0, max_depth=3, path=[]):
        """Recursive function to explore all cases (Tree of Thoughts)."""
        self.nodes_explored += 1
        
        # Memoization check (DP)
        problem_hash = hash(problem)
        if problem_hash in self.memo:
            self.memo_hits += 1
            return self.memo[problem_hash]

        if depth >= max_depth:
            return f"Terminal Node: Final evaluation for path {' -> '.join(path)}"

        print(f"[DEPTH {depth}] Exploring cases for: {problem[:50]}...")
        
        # 1. Identify sub-cases/permutations
        branch_prompt = f"""Identify all possible cases, permutations, or decision branches for this problem. 
        Return a JSON object with a 'branches' list. Each branch should have a 'title' and 'description'."""
        
        branches_json = await self.get_thoughts(problem, branch_prompt)
        try:
            branches = json.loads(branches_json).get('branches', [])
        except:
            return "Failed to parse branches."

        results = []
        for branch in branches:
            branch_title = branch['title']
            # Recursive call (Exploring this path)
            result = await self.deep_dive(
                branch['description'], 
                depth + 1, 
                max_depth, 
                path + [branch_title]
            )
            results.append({branch_title: result})

        # Store in Memo (DP)
        self.memo[problem_hash] = results
        return results

async def main():
    api_key = os.getenv("OPENROUTER_API_KEY")
    engine = LogicEngine(api_key)
    
    problem = "How to maximize profit for a new sustainable clothing brand in a competitive market?"
    
    print("--- Starting Deep Dive ---")
    final_tree = await engine.deep_dive(problem)
    
    # Save results
    with open('logic_results.json', 'w') as f:
        json.dump(final_tree, f, indent=4)
        
    print(f"--- Exploration Complete ---")
    print(f"Nodes Explored: {engine.nodes_explored}")
    print(f"Memo Hits: {engine.memo_hits}")

if __name__ == "__main__":
    asyncio.run(main())
