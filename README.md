<h1>2048 Solver using Monte Carlo Tree Search (MCTS)</h1>

This is a small project where I built an algorithm to automatically play the game 2048. The algorithm is based on Monte Carlo Tree Search (MCTS), which turned out to be a very interesting and powerful technique to learn and experiment with.

My end goal was to have the algorithm play the actual 2048 game in a web browser using Selenium, but before doing that, I first needed to make sure the algorithm itself worked correctly in a simulated environment.

<h2>Project Structure</h2>

The MCTS logic lives inside the /algorithm directory and is split into four main files:

<i>the_cfg.py</i>

<p>This file stores all configuration variables in one place, such as:</p>
<ul>
  <li>board size</li>
  <li>MCTS depth</li>
  <li>number of iterations</li>
  <li>exploration constant (c)</li>
  <li>reward coefficients</li>
  <li>URL for the web version of the game</li>
</ul>
<p>Keeping these values in a single file made testing much easier, since I could tweak parameters without changing values throughout the codebase.</p>
<br>
<i>the_game.py</i>
<p>This file defines the game mechanics:</p>
<ul>
<li>game rules</li>
<li>legal moves</li>
<li>the 4x4 board</li>
<li>spawning a random tile after each move</li>
</ul>
<p>I implemented the logic for moving the board to the <b>left</b> directly. To handle right, up, and down moves, I reused the same logic by applying <i>reverse()</i> and <i>transpose()</i> operations.
For example, a right move is implemented by reversing the board, applying the left move, and then reversing it back.</p>
<br>
<i>the_mcts.py</i>
<p>This is the core of the project and contains the Monte Carlo Tree Search implementation. In simple terms, the algorithm explores many possible future game states and chooses moves based on which simulations lead to better outcomes on average (this is obviously a simplified explanation).
<br>
The most important parameters here are:</p>
<ul>
<li>search depth</li>
<li>number of iterations</li>
<li>exploration constant <i>c</i></li>
<li>reward values for different board features</li>
</ul>
<p>I experimented with these values extensively to see how they affected performance.</p>
<br>
<i>gameplay.py</i>
<p>This file connects everything together and runs the algorithm.</p>
<p>It follows the four standard steps of MCTS:</p>
<ol>
<li>Selection – walking down the tree and choosing promising moves</li>
<li>Expansion – adding one new node to the tree</li>
<li>Simulation – simulating the game forward to a given depth</li>
<li>Backpropagation – propagating the reward back up the tree</li>
</ol>

<h2>Experiments and Results</h2>
<p>I started with a simple script called one_game.py, which simulates a single game. I used this mainly to test how different parameters affected the algorithm’s behavior.</p>
<p>After that, I realized I needed more structured testing.</p>
<i>single_cfg_sim.py</i>
<p>This script runs 20 games using one fixed configuration and outputs basic statistics.</p>
<i>multi_cfg_sim.py</i>
<p>This script reads a JSON file containing different configurations and tests variations of:</p>
    <ul>
        <li>depth</li>
        <li>iterations</li>
        <li>exploration constant <i>c</i></li>
        <li>reward coefficient for empty tiles</li>
    </ul>
<p>I ran this using four different JSON files, each one changing only a single parameter.
All results were saved as CSV files in the <i>sims_results</i> folder.</p>

<h2>Reward Design and Change in Strategy</h2>
<p>Initially, only a few games reached 1024, some reached 512, and most ended around 256. I thought the project was basically done and that MCTS just wasn’t strong enough to solve the game.</p>
<p>I then added a reward for empty tiles (more empty tiles = higher reward), which helped slightly.</p>
<p>I also noticed that the algorithm didn’t follow common human strategies, such as:</p>
<ul>
    <li>favoring only two directions (e.g. left and down)</li>
    <li>keeping the largest tile in a corner</li>
    <li>maintaining a monotonic board (tiles decreasing away from the corner)</li>
</ul>
<p>To address this, I modified the algorithm so it had a 70% chance to choose left or down before trying up or right. I also tried encouraging a monotonic tile ordering.</p>
<p>Surprisingly, performance actually got worse. And I gave up, at least for a few weeks...</p>
<h2>Life is simple</h2>
<p>At this point I was tired. I guess you would call this a burn out, I tried and failed multiple times. After a while I tried again but I decided to take a different approach.</p>
<i>reward = sum_of_all_tiles</i>
<p>This worked much better:</p>
<ul>
    <li>1024 appeared more frequently (about a 22% increase)</li>
    <li>512 appeared in ~85% of games</li>
    <li>and eventually, one simulation reached 2048</li>
</ul>
<p>This is where my algorithm beat the game, finally! After trying multiple different configurations and reward equations, the simplest one turned out the be the best performing one.</p>
<p>This algorithm was so sophisticated, so not only did it beat the game but also taught me a <b>valuable life lesson!</b></p>

<h2>Playing the Real Game with Selenium</h2>
<p>The second part of the project involved connecting the algorithm to the real browser version of 2048 (mostly so I could show it off).</p>
<p>I used <b>Selenium</b> to control the game, specifically the version hosted at <b>2048.ninja</b>. The algorithm reads the board state, decides on a move, and plays the game automatically in the browser.</p>
<h3>How to Run</h3>
<ol>
    <li>Clone the repo</li>
    <li>Create/activate a virtual environment</li>
    <li>Install all the dependecies</li>
    <li>Run the browser version:<p>python3 web_sim.py
</p></li>
</ol>
<h2>Final Notes</h2>
<p>This was my first time building something like this from scratch. I learned a lot about MCTS, reward design, experimentation, and debugging complex behavior in seemingly simple games.</p>
<p>I’d love feedback on both the project itself and the documentation.</p>
<p>Is this README too informal, or just the right amount? Reach out to me on <a href="https://www.linkedin.com/in/tarikgusic/">linkedIn</a>! </p>
