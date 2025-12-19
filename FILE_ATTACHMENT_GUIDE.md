# File Attachment Feature - User Guide

## 📎 Overview

The AI assistant can now read and process files! You can attach documents, code files, images, and more, and the assistant will read them to help you with tasks.

---

## 🚀 How to Use

### 1. Click the 📎 Button
In the GUI, next to the send button, you'll see a **📎 (paperclip)** button. Click it to attach files.

### 2. Select Files
A file dialog will open. You can select one or multiple files:
- Hold **Ctrl** to select multiple files
- Or select them one by one

### 3. Files are Attached
Once attached, you'll see:
- "📎 Attached: filename.txt" message in chat
- The 📎 button shows count: **📎(2)** if you have 2 files attached

### 4. Send Your Command
Type your command and press Enter. Examples:
```
"Summarize this document"
"What are the key points in these files?"
"Find all email addresses"
"Translate this to Spanish"
"What programming language is this code?"
"Count the words in this document"
"Extract data from this file"
```

### 5. AI Reads and Processes
The assistant will:
- Read all attached files
- Include the content in its context
- Perform your requested task
- Clear the attachments automatically

---

## 📄 Supported File Types

### ✅ Text Files (Work Immediately)
- `.txt` - Plain text
- `.md` - Markdown
- `.py`, `.js`, `.java`, `.cpp`, `.c` - Code files
- `.json`, `.xml`, `.csv` - Data files
- `.html`, `.css` - Web files
- `.log` - Log files

### 📕 Documents (Require Additional Packages)
- `.pdf` - PDF documents
  - Install: `pip install PyPDF2`
- `.docx`, `.doc` - Word documents
  - Install: `pip install python-docx`
- `.xlsx`, `.xls` - Excel spreadsheets
  - Install: `pip install openpyxl`

### 🖼️ Images (With OCR - Already Available)
- `.png`, `.jpg`, `.jpeg`, `.bmp`, `.tiff`
- Uses pytesseract to extract text from images
- Already installed with vision system

---

## 💡 Example Use Cases

### 1. Document Analysis
```
Attach: report.pdf
Command: "Summarize the key findings in this report"
```

### 2. Code Review
```
Attach: script.py
Command: "Review this code and suggest improvements"
```

### 3. Data Extraction
```
Attach: contacts.txt
Command: "Extract all email addresses and phone numbers"
```

### 4. Translation
```
Attach: document.txt
Command: "Translate this document to French"
```

### 5. Multiple Files
```
Attach: file1.txt, file2.txt, file3.txt
Command: "Compare these files and find the differences"
```

### 6. Image OCR
```
Attach: screenshot.png
Command: "Extract all text from this image"
```

### 7. Spreadsheet Analysis
```
Attach: data.xlsx
Command: "What are the total sales in this spreadsheet?"
```

---

## ⚙️ Technical Details

### File Size Limit
- Each file is limited to **5000 characters** in the LLM context
- This prevents token overflow
- Longer files show "[Content truncated...]"

### Processing
1. Click 📎 → Select files
2. Files shown in chat: "📎 Attached: filename"
3. Type command and send
4. System reads files: "Reading files..." status
5. Content added to LLM context
6. AI processes and responds
7. Attachments cleared automatically

### File Content Example
When you attach a file, the system sends this to the LLM:
```
Your command: "summarize this"

[Attached files:]

--- File: document.txt ---
[file content here]
```

---

## 🔧 Installing Optional Dependencies

For full format support:

### PDF Support
```bash
pip install PyPDF2
```

### Word Document Support
```bash
pip install python-docx
```

### Excel Support
```bash
pip install openpyxl
```

### All at Once
```bash
pip install PyPDF2 python-docx openpyxl
```

---

## 🧪 Testing

Test the file reader:
```bash
python test_file_reader.py
```

This will:
- Show all supported formats
- Test reading config.py, SYSTEM_STATUS.md, etc.
- Display first 500 characters of each file

---

## 🎯 Tips & Tricks

### Multiple Files
- Attach multiple related files for comparison
- The AI can see all of them at once
- Example: "Compare file1 and file2"

### Clear Before Sending
- Files are cleared after sending
- If you want to keep them, attach again
- Check the 📎(count) to see how many are attached

### Large Files
- Files over 5000 chars are truncated
- For large files, ask specific questions
- Example: "Find section about X in this file"

### Code Analysis
- Attach code files for review
- Ask about bugs, improvements, documentation
- Example: "Explain what this function does"

### Data Processing
- CSV, JSON files work great
- Ask for parsing, filtering, analysis
- Example: "List all users with status 'active'"

---

## 🐛 Troubleshooting

### "Cannot read PDF"
Install: `pip install PyPDF2`

### "Cannot read Word doc"
Install: `pip install python-docx`

### "Cannot read Excel"
Install: `pip install openpyxl`

### "OCR not available"
Already installed with vision system. Check pytesseract installation.

### File Not Found
Make sure the file path is correct and file exists.

---

## 📋 Summary

The file attachment feature allows you to:
- 📎 Attach any supported file type
- 📄 Text files work immediately
- 📕 Install packages for PDF/Word/Excel
- 🖼️ OCR works on images (already available)
- 💬 Ask the AI to process the content
- 🧹 Files auto-clear after sending

**Try it now!** Attach `sample_document.txt` and ask "Summarize this document"
