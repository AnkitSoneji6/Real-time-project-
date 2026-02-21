from fpdf import FPDF

pdf = FPDF()
pdf.add_page()
pdf.set_font("Arial", size=15)
pdf.cell(200, 10, txt="John Doe", ln=1, align="C")
pdf.set_font("Arial", size=12)
pdf.cell(200, 10, txt="Python Developer", ln=2, align="C")
pdf.cell(200, 10, txt="Skills: Python, React, Streamlit, Machine Learning", ln=3, align="L")
pdf.cell(200, 10, txt="Experience: 5 years building scalable web applications.", ln=4, align="L")

pdf.output("d:/Project-1/resume.pdf")
print("PDF created.")
