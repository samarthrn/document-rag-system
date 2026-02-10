import os

def create_real_test_folder():
    base_dir = "company_knowledge_base"
    
    # Define the structure and content
    structure = {
        "engineering": {
            "sprint_notes.txt": "We are using Python 3.11 and FastAPI for the backend. The database is PostgreSQL with pgvector extension.",
            "tech_stack.md": "Frontend: React. Backend: Python. Infrastructure: AWS EC2 and RDS."
        },
        "hr/policy": {
            "leave_policy.txt": "Employees get 20 days of paid time off per year. Sick leave requires a medical certificate after 3 days.",
            "benefits.docx": "We offer health insurance, dental plans, and a 401k matching program up to 5%."
        },
        "finance": {
            "budget_2024.txt": "The total budget for the R&D department is $500,000 for the upcoming fiscal year."
        }
    }

    for folder, files in structure.items():
        path = os.path.join(base_dir, folder)
        os.makedirs(path, exist_ok=True)
        for filename, content in files.items():
            with open(os.path.join(path, filename), "w") as f:
                f.write(content)
    
    print(f"Created folder: {base_dir} with {len(structure)} sub-folders.")

if __name__ == "__main__":
    create_real_test_folder()