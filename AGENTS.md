# Agent Instructions & Guidelines — EnerVision

> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Master Reference File:** [PROJECT_REFERENCE.md](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/PROJECT_REFERENCE.md)

---

## 1. Prime Directives for Antigravity Agent

1. **Incremental 14-Week Development:**
   - Wait for the user to specify the active week (e.g., Week 1, Week 2).
   - Implement **ONLY** the designated scope for that week.
   - **DO NOT** implement future weeks early or jump ahead.

2. **No Data Fabrication:**
   - Never invent or fabricate building IDs, sensor readings, model accuracy scores, or dataset statistics.
   - All experimental figures must be derived from actual execution on real data from the Building Data Genome Project 2 (BDG2).
   - If dataset files are missing, inform the user and specify the required files and acquisition steps.

3. **Strict Scope Discipline (Academic Project Constraints):**
   - Focus strictly on **ONE** selected non-residential building and its primary electricity meter.
   - **Prohibited:** Microservices, Kubernetes, complex cloud deployments, distributed systems, IoT hardware, and multi-building enterprise tooling.
   - **Allowed Architecture:** Clean Three-Layer Monolith (Bootstrap 5 Frontend + PHP PDO Backend + MySQL Database + Python Scikit-learn ML Module).

4. **Tech Stack Enforcement:**
   - **Frontend:** HTML5, CSS3, JavaScript (ES6+), Bootstrap 5.
   - **Backend:** PHP (native/clean MVC, PDO prepared statements).
   - **Database:** MySQL (InnoDB).
   - **ML Pipeline:** Python (Pandas, NumPy, Scikit-learn, Matplotlib).
   - **Local Environment:** XAMPP (Apache, MySQL) + Python environment.

---

## 2. Weekly Execution Workflow

At the start of any weekly prompt:
1. Inspect existing files and project structure.
2. Confirm what was already implemented in prior weeks without destroying working code.
3. Implement only the current week's targets.
4. Verify the changes (syntax checks, script execution, database tests).
5. Output the standard progress report:
   - **Completed**
   - **Files Changed**
   - **Testing**
   - **Output**
   - **Issues**
   - **Next Week**
