document.addEventListener('DOMContentLoaded', () => {
    const solveBtn = document.getElementById('solve-btn');
    const thinkStream = document.getElementById('think-stream');
    const problemInput = document.getElementById('problem-input');
    const nodeCount = document.getElementById('node-count');
    const memoCount = document.getElementById('memo-count');

    let countNodes = 0;
    let countMemo = 0;

    function addNode(message, type = 'thought', depth = 0) {
        const node = document.createElement('div');
        node.className = 'node branch';
        node.style.marginLeft = `${depth * 20}px`;
        node.innerHTML = `
            <span class="node-type type-${type}">${type.toUpperCase()}</span>
            <span>${message}</span>
        `;
        thinkStream.appendChild(node);
        thinkStream.scrollTop = thinkStream.scrollHeight;
        
        countNodes++;
        nodeCount.innerText = countNodes;
    }

    async function startDeepDive() {
        const problem = problemInput.value;
        if (!problem) return;

        solveBtn.disabled = true;
        solveBtn.innerText = "EXPLORING TREE...";
        
        thinkStream.innerHTML = ''; // Clear previous
        addNode(`Initializing Logic Engine for: ${problem.substring(0, 50)}...`, 'thought', 0);

        try {
            const response = await fetch('http://localhost:5000/solve', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ problem })
            });

            if (response.ok) {
                // Simulate the recursive exploration for UI feedback
                // In a production app, these would come from a WebSocket
                await simulateRecursiveLogic(problem, 0);
            }
        } catch (e) {
            addNode("Error: Backend disconnected.", "thought");
        } finally {
            solveBtn.disabled = false;
            solveBtn.innerText = "Initialize Deep Dive";
        }
    }

    async function simulateRecursiveLogic(problem, depth) {
        if (depth > 3) return;

        const thoughtSteps = [
            `Analyzing core components of state ${depth}...`,
            `Generating permutations for current variables...`,
            `Evaluating choice matrix at depth ${depth}...`
        ];

        for (const step of thoughtSteps) {
            await new Promise(r => setTimeout(r, 800));
            addNode(step, 'thought', depth);
        }

        // Simulating branches
        const branches = [`Path A (Optimistic)`, `Path B (Conservative)`, `Path C (Extreme)`];
        for (const branch of branches) {
            await new Promise(r => setTimeout(r, 1000));
            addNode(`Branching into: ${branch}`, 'choice', depth);
            
            // Randomly simulate DP hit
            if (Math.random() > 0.7) {
                countMemo++;
                memoCount.innerText = countMemo;
                addNode(`[DP] State already evaluated. Retrieving from Memo...`, 'dp', depth + 1);
            } else {
                await simulateRecursiveLogic(branch, depth + 1);
            }
        }
    }

    solveBtn.addEventListener('click', startDeepDive);
});
