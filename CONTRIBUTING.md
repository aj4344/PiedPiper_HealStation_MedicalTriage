# Contributing to HealStation AI

Thank you for considering contributing to HealStation AI! We welcome contributions from developers, healthcare professionals, designers, and anyone passionate about improving healthcare access.

## 🤝 How to Contribute

### 1. **Report Bugs**
- Use GitHub Issues
- Include: OS, Python version, Node version, error messages, steps to reproduce
- Tag with `bug` label

### 2. **Suggest Features**
- Open a GitHub Issue with `enhancement` label
- Describe: problem being solved, proposed solution, alternatives considered
- Consider healthcare privacy and ethical implications

### 3. **Submit Code**
- Fork the repository
- Create a feature branch: `git checkout -b feature/amazing-feature`
- Follow coding standards (see below)
- Write tests for new features
- Update documentation (README, comments)
- Submit Pull Request with clear description

### 4. **Improve Documentation**
- Fix typos, clarify instructions, add examples
- Update README, API docs, or code comments
- Translate content to Hindi/Marathi or other Indian languages

---

## 💻 Development Guidelines

### **Code Style**

**Python (Backend):**
- Follow PEP 8 style guide
- Use type hints where possible
- Add docstrings for functions/classes
- Format with `black` and lint with `flake8`

```python
def get_doctor_response(patient_text: str, language: str = "en") -> dict:
    """
    Generate AI medical consultation response.
    
    Args:
        patient_text: Patient's symptom description
        language: Language code (en, hi, mr)
    
    Returns:
        Dictionary containing doctor response and metadata
    """
    pass
```

**JavaScript/React (Frontend):**
- Use ES6+ syntax
- Functional components with hooks
- PropTypes or TypeScript for type checking
- Format with Prettier, lint with ESLint

```jsx
const Component = ({ prop1, prop2 }) => {
  const [state, setState] = useState(null);
  
  useEffect(() => {
    // Effect logic
  }, [dependency]);
  
  return <div>Content</div>;
};
```

### **Commit Messages**
Follow conventional commits:
```
feat: Add Hindi voice support
fix: Resolve LocationIQ API timeout
docs: Update installation instructions
refactor: Improve doctor search algorithm
test: Add unit tests for triage logic
```

### **Branch Naming**
```
feature/feature-name
bugfix/issue-description
docs/documentation-update
refactor/code-improvement
```

---

## 🧪 Testing

### **Before Submitting PR:**
1. Test locally with both backend and frontend running
2. Test with all 3 languages (English, Hindi, Marathi)
3. Test voice input, file upload, and doctor search
4. Check console for errors
5. Verify mobile responsiveness (if UI changes)

### **Running Tests:**
```bash
# Backend tests (when available)
pytest tests/

# Frontend tests
cd frontend
npm run test
```

---

## 🔒 Security & Privacy

### **Important Rules:**
- ✅ Never commit API keys or sensitive data
- ✅ Never store patient health information
- ✅ Always use HTTPS for production
- ✅ Validate and sanitize all user inputs
- ✅ Follow HIPAA/GDPR principles (even if not legally required)
- ✅ Include medical disclaimers

### **Reporting Security Issues:**
Do NOT open public issues for security vulnerabilities.
Email: [Insert security contact email]

---

## 🌍 Internationalization (i18n)

### **Adding New Languages:**
1. Add translations to `frontend/src/constants/translations.js`
2. Add TTS voice in `voice_of_the_doctor.py`
3. Test transcription accuracy with sample audio
4. Update language selector UI

Example:
```javascript
// translations.js
ta: {  // Tamil
  language_name: "தமிழ்",
  header: "🩺 ஹீல்ஸ்டேஷன் AI: மருத்துவர் உதவியாளர்",
  // ... more translations
}
```

---

## 🏥 Medical Accuracy

### **Contributing Medical Features:**
- Cite medical sources when adding diagnostic logic
- Consult healthcare professionals when possible
- Always include disclaimers
- Do NOT make definitive diagnosis claims
- Focus on triage and education, not treatment

### **Unacceptable Contributions:**
- ❌ Fake doctor/hospital data
- ❌ Misleading medical information
- ❌ Features that claim to replace doctors
- ❌ Diagnostic features without proper disclaimers

---

## 📝 Pull Request Process

1. **Fork & Clone**
   ```bash
   git clone https://github.com/YOUR_USERNAME/HealStation-AI.git
   cd HealStation-AI
   git checkout -b feature/your-feature
   ```

2. **Develop & Test**
   - Make changes
   - Test thoroughly
   - Update docs if needed

3. **Commit & Push**
   ```bash
   git add .
   git commit -m "feat: description of changes"
   git push origin feature/your-feature
   ```

4. **Create PR**
   - Go to GitHub and create Pull Request
   - Fill out PR template
   - Link related issues
   - Add screenshots/videos for UI changes

5. **Review Process**
   - Maintainers will review within 3-5 days
   - Address feedback promptly
   - Once approved, PR will be merged

---

## 🎨 UI/UX Contributions

### **Design Principles:**
- Accessibility first (WCAG 2.1 AA)
- Mobile-responsive (320px - 4K)
- Support for users with low digital literacy
- Language-appropriate fonts and layouts
- Medical UI should be calming (soft colors, clear hierarchy)

### **Submitting Design Changes:**
- Include before/after screenshots
- Test on multiple devices
- Consider color-blind users
- Maintain glassmorphism theme consistency

---

## 🐛 Bug Report Template

```markdown
**Bug Description:**
Clear description of the bug

**Steps to Reproduce:**
1. Go to '...'
2. Click on '...'
3. See error

**Expected Behavior:**
What should happen

**Actual Behavior:**
What actually happens

**Environment:**
- OS: [Windows 11 / macOS 14 / Ubuntu 22.04]
- Browser: [Chrome 120 / Safari 17]
- Python: [3.10 / 3.11 / 3.13]
- Node: [18.17.0 / 20.10.0]

**Screenshots:**
If applicable

**Error Messages:**
```
Paste console/terminal errors
```
```

---

## 💡 Feature Request Template

```markdown
**Feature Description:**
Clear description of proposed feature

**Problem It Solves:**
What user pain point does this address?

**Proposed Solution:**
How should it work?

**Alternatives Considered:**
Other approaches you've thought about

**Healthcare Context:**
How does this help patients or doctors?

**Privacy/Security Implications:**
Any concerns to consider?
```

---

## 📞 Communication

- **GitHub Issues:** Bug reports, feature requests
- **GitHub Discussions:** General questions, ideas, showcase
- **Pull Requests:** Code contributions

---

## 🏆 Recognition

Contributors will be:
- Listed in README.md
- Credited in release notes
- Invited to project Discord/Slack (if established)
- Given "Contributor" badge on GitHub

---

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

## 🙏 Thank You!

Every contribution, big or small, helps make healthcare more accessible. Thank you for being part of this mission!

---

**Questions?** Open a GitHub Discussion or reach out to maintainers.
