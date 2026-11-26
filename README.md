# Smart Attendance System
A local OOPS mini project with a Java backend and Python Streamlit interface. Java handles registration, duplicate checking, attendance updates and persistent TSV storage. Streamlit calls Java using subprocess and displays reports.

## Run in VS Code
Install JDK 17 or 21 and Python 3.10–3.12, and ensure `java`, `javac` and `python` work in the terminal. Open this folder in VS Code and run:

```sh
python -m pip install -r requirements.txt
python -m streamlit run streamlit/app.py
```
Open http://localhost:8501. Java is compiled automatically. Register sample students, mark attendance and download reports.

## OOPS concepts
- Encapsulation: private fields and getters.
- Abstraction: abstract Person class.
- Inheritance: Student extends Person.
- Polymorphism: Student overrides row(), invoked through a Person reference.
- Composition: AttendanceManager manages student and attendance records.

## Storage and limitations
Local TSV files in data/ are generated automatically; no SQLite or external database is required. Existing SQLite records from older prototypes are not imported. One attendance entry per student per date; saving again updates it. This is a local single-process demonstration, not a production multi-user service; no authentication or facial recognition. Use fictional student data for demonstrations. Do not upload private attendance records.

## GitHub
Create an empty repository and upload the extracted source files, retaining folder structure and .gitignore. GitHub stores source code; it does not run the Streamlit server. A hosted deployment would also require a Java JDK and persistent storage.
