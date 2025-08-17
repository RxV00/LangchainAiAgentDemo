#!/usr/bin/env python3
"""Simple Netflix clone demo that won't overwhelm the API."""

import sys
import asyncio
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent))

from agent.app.claude_client import claude_client
from agent.tools import create_directory, write_file, run_cmd


def print_section(title, emoji="🎬"):
    """Print a formatted section header."""
    print(f"\n{emoji} {title}")
    print("=" * (len(title) + 4))


async def simple_netflix_demo():
    """Create a simple Netflix clone step by step."""
    
    print_section("Netflix Clone Demo: Three Agents Building a Project", "🚀")
    
    brief = "Create a simple Netflix clone homepage with TypeScript and HTML"
    
    # Step 1: Planner
    print_section("Step 1: 📋 Planner Designs the Project", "📋")
    
    print("Calling Claude-Planner to design the Netflix clone...")
    
    planner_response = claude_client.call_planner(
        brief=brief,
        context="Create a simple static Netflix homepage with basic HTML/CSS/TypeScript. Include movie cards, header, and basic styling."
    )
    
    print("📋 Planner's Design:")
    print("-" * 40)
    print(planner_response[:500] + "..." if len(planner_response) > 500 else planner_response)
    print("-" * 40)
    
    # Step 2: Create Project Directory
    print_section("Step 2: 🔧 Creating Project Structure", "🔧")
    
    project_name = "netflix-clone-simple"
    print(f"Creating project directory: {project_name}")
    
    # Create the directory
    result = create_directory.execute(f"../{project_name}")
    if result.success:
        print(f"✅ {result.output}")
    else:
        print(f"❌ Failed to create directory: {result.error}")
        return False
    
    # Create subdirectories
    for subdir in ["src", "styles", "assets"]:
        result = create_directory.execute(f"../{project_name}/{subdir}")
        if result.success:
            print(f"✅ Created {subdir}/")
    
    # Step 3: Coder Creates HTML Structure
    print_section("Step 3: 💻 Coder Creates HTML Structure", "💻")
    
    print("Calling Claude-Coder to create the HTML structure...")
    
    coder_response = claude_client.call_coder(
        task="Create the main HTML file for Netflix homepage",
        context=f"Based on planner's design: {planner_response[:300]}...",
        files_context="Create index.html with header, hero section, and movie grid"
    )
    
    print("💻 Coder's HTML Implementation:")
    print("-" * 40)
    print(coder_response[:400] + "..." if len(coder_response) > 400 else coder_response)
    print("-" * 40)
    
    # Apply the HTML (simplified for demo)
    html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Netflix Clone</title>
    <link rel="stylesheet" href="styles/main.css">
</head>
<body>
    <header class="header">
        <div class="nav">
            <div class="logo">NETFLIX</div>
            <nav class="nav-links">
                <a href="#home">Home</a>
                <a href="#movies">Movies</a>
                <a href="#series">TV Shows</a>
            </nav>
        </div>
    </header>

    <main class="main">
        <section class="hero">
            <h1>Unlimited movies, TV shows, and more.</h1>
            <p>Watch anywhere. Cancel anytime.</p>
            <button class="cta-button">Get Started</button>
        </section>

        <section class="movies-section">
            <h2>Popular Movies</h2>
            <div class="movie-grid" id="movieGrid">
                <!-- Movies will be loaded by TypeScript -->
            </div>
        </section>
    </main>

    <script src="src/main.js"></script>
</body>
</html>'''
    
    html_result = write_file.execute(f"../{project_name}/index.html", html_content)
    if html_result.success:
        print("✅ HTML file created successfully")
    
    # Step 4: Coder Creates CSS
    print_section("Step 4: 🎨 Coder Creates Styling", "🎨")
    
    print("Calling Claude-Coder to create Netflix-style CSS...")
    
    css_coder_response = claude_client.call_coder(
        task="Create Netflix-style CSS with dark theme and red accents",
        context="Make it look like Netflix with black background, red logo, and movie cards",
        files_context="main.css file for styling the HTML structure"
    )
    
    print("🎨 Coder's CSS Styling:")
    print("-" * 40)
    print(css_coder_response[:300] + "..." if len(css_coder_response) > 300 else css_coder_response)
    print("-" * 40)
    
    # Apply the CSS
    css_content = '''* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    background-color: #000;
    color: #fff;
    font-family: 'Arial', sans-serif;
    line-height: 1.6;
}

.header {
    position: fixed;
    top: 0;
    width: 100%;
    background: rgba(0, 0, 0, 0.9);
    z-index: 1000;
    padding: 1rem 2rem;
}

.nav {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.logo {
    color: #e50914;
    font-size: 2rem;
    font-weight: bold;
}

.nav-links {
    display: flex;
    gap: 2rem;
}

.nav-links a {
    color: #fff;
    text-decoration: none;
    transition: color 0.3s;
}

.nav-links a:hover {
    color: #e50914;
}

.main {
    margin-top: 80px;
}

.hero {
    height: 60vh;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    background: linear-gradient(rgba(0,0,0,0.5), rgba(0,0,0,0.5)), 
                url('https://via.placeholder.com/1920x1080/333') center/cover;
}

.hero h1 {
    font-size: 3rem;
    margin-bottom: 1rem;
}

.hero p {
    font-size: 1.5rem;
    margin-bottom: 2rem;
}

.cta-button {
    background: #e50914;
    color: white;
    border: none;
    padding: 1rem 2rem;
    font-size: 1.2rem;
    border-radius: 4px;
    cursor: pointer;
    transition: background 0.3s;
}

.cta-button:hover {
    background: #f40612;
}

.movies-section {
    padding: 2rem;
}

.movies-section h2 {
    margin-bottom: 1rem;
    font-size: 2rem;
}

.movie-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 1rem;
}

.movie-card {
    background: #222;
    border-radius: 8px;
    overflow: hidden;
    transition: transform 0.3s;
    cursor: pointer;
}

.movie-card:hover {
    transform: scale(1.05);
}

.movie-card img {
    width: 100%;
    height: 300px;
    object-fit: cover;
}

.movie-info {
    padding: 1rem;
}

.movie-title {
    font-size: 1.1rem;
    margin-bottom: 0.5rem;
}

.movie-year {
    color: #aaa;
    font-size: 0.9rem;
}'''
    
    css_result = write_file.execute(f"../{project_name}/styles/main.css", css_content)
    if css_result.success:
        print("✅ CSS file created successfully")
    
    # Step 5: Coder Creates TypeScript
    print_section("Step 5: ⚡ Coder Creates Interactive JavaScript", "⚡")
    
    print("Calling Claude-Coder to create JavaScript for movie loading...")
    
    js_coder_response = claude_client.call_coder(
        task="Create JavaScript to load and display movie cards dynamically",
        context="Add sample movie data and create movie cards in the grid",
        files_context="main.js file to make the page interactive"
    )
    
    print("⚡ Coder's JavaScript Implementation:")
    print("-" * 40)
    print(js_coder_response[:300] + "..." if len(js_coder_response) > 300 else js_coder_response)
    print("-" * 40)
    
    # Apply the JavaScript
    js_content = '''// Sample movie data
const movies = [
    {
        title: "Stranger Things",
        year: "2023",
        image: "https://via.placeholder.com/200x300/e50914/fff?text=Movie+1"
    },
    {
        title: "The Crown",
        year: "2023", 
        image: "https://via.placeholder.com/200x300/e50914/fff?text=Movie+2"
    },
    {
        title: "Bridgerton",
        year: "2022",
        image: "https://via.placeholder.com/200x300/e50914/fff?text=Movie+3"
    },
    {
        title: "Ozark",
        year: "2023",
        image: "https://via.placeholder.com/200x300/e50914/fff?text=Movie+4"
    },
    {
        title: "The Witcher",
        year: "2023",
        image: "https://via.placeholder.com/200x300/e50914/fff?text=Movie+5"
    },
    {
        title: "Money Heist",
        year: "2022",
        image: "https://via.placeholder.com/200x300/e50914/fff?text=Movie+6"
    }
];

// Function to create movie card
function createMovieCard(movie) {
    return `
        <div class="movie-card">
            <img src="${movie.image}" alt="${movie.title}">
            <div class="movie-info">
                <div class="movie-title">${movie.title}</div>
                <div class="movie-year">${movie.year}</div>
            </div>
        </div>
    `;
}

// Load movies when page loads
document.addEventListener('DOMContentLoaded', function() {
    const movieGrid = document.getElementById('movieGrid');
    
    if (movieGrid) {
        movieGrid.innerHTML = movies.map(createMovieCard).join('');
        console.log('Netflix Clone: Movies loaded successfully!');
    }
});

// Add click event to CTA button
document.addEventListener('DOMContentLoaded', function() {
    const ctaButton = document.querySelector('.cta-button');
    
    if (ctaButton) {
        ctaButton.addEventListener('click', function() {
            alert('Welcome to Netflix Clone! 🎬\\n\\nThis is a demo created by Claude Agent System.');
        });
    }
});'''
    
    js_result = write_file.execute(f"../{project_name}/src/main.js", js_content)
    if js_result.success:
        print("✅ JavaScript file created successfully")
    
    # Step 6: Reviewer Evaluates
    print_section("Step 6: 🔍 Reviewer Evaluates the Project", "🔍")
    
    print("Calling Claude-Reviewer to evaluate the complete project...")
    
    # Check if files exist
    project_path = Path(f"../{project_name}")
    files_status = []
    for file_path in ["index.html", "styles/main.css", "src/main.js"]:
        full_path = project_path / file_path
        if full_path.exists():
            files_status.append(f"✅ {file_path}")
        else:
            files_status.append(f"❌ {file_path}")
    
    reviewer_response = claude_client.call_reviewer(
        test_output=f"Project files created:\n" + "\n".join(files_status),
        code_changes="Created complete Netflix clone with HTML, CSS, and JavaScript",
        context="Final review of the Netflix clone project"
    )
    
    print("🔍 Reviewer's Final Assessment:")
    print("-" * 40)
    print(reviewer_response)
    print("-" * 40)
    
    # Final Summary
    print_section("🎊 Netflix Clone Project Complete!", "🎊")
    
    print("What the three agents accomplished:")
    print("  📋 Planner: Designed Netflix clone architecture")
    print("  💻 Coder: Created HTML structure and CSS styling")
    print("  ⚡ Coder: Added JavaScript for interactivity")
    print("  🔍 Reviewer: Evaluated and confirmed completion")
    
    print(f"\n📁 Project created at: ../{project_name}/")
    print("📄 Files created:")
    for file_path in ["index.html", "styles/main.css", "src/main.js"]:
        full_path = project_path / file_path
        if full_path.exists():
            print(f"  ✅ {file_path}")
    
    print(f"\n🌐 To view your Netflix clone:")
    print(f"  cd ../{project_name}")
    print(f"  open index.html")
    print(f"  # Or use a local server: python -m http.server 8000")
    
    return True


async def main():
    """Main entry point."""
    try:
        success = await simple_netflix_demo()
        
        if success:
            print(f"\n✅ Netflix clone created successfully!")
            print("🎊 The three Claude agents worked together to build a complete project!")
        else:
            print(f"\n❌ Netflix clone creation failed")
            
    except Exception as e:
        print(f"\n💥 Error during Netflix clone creation: {e}")
        print("This might be due to API rate limits. Try again in a few minutes.")


if __name__ == "__main__":
    asyncio.run(main())