name: Bug Report
description: Report a bug or issue with the skill
title: "[BUG] "
labels: ["bug"]

body:
  - type: markdown
    attributes:
      value: |
        Thank you for reporting an issue! Please fill out the following information to help us understand and fix the problem.

  - type: textarea
    id: description
    attributes:
      label: Description
      description: What is the issue?
      placeholder: Describe the bug or problem you encountered
    validations:
      required: true

  - type: textarea
    id: steps
    attributes:
      label: Steps to Reproduce
      description: How can we reproduce this issue?
      placeholder: |
        1. When asking Claude about...
        2. I used the code example for...
        3. The result was...
    validations:
      required: false

  - type: textarea
    id: expected
    attributes:
      label: Expected Behavior
      description: What should happen?
      placeholder: Describe what you expected to see
    validations:
      required: false

  - type: textarea
    id: actual
    attributes:
      label: Actual Behavior
      description: What actually happened?
      placeholder: Describe what actually happened
    validations:
      required: false

  - type: dropdown
    id: section
    attributes:
      label: Which section is affected?
      options:
        - "SKILL.md (Core documentation)"
        - "Examples (Code samples)"
        - "README.md"
        - "Framework integration (React/Next.js)"
        - "Plugin documentation"
        - "Other"

  - type: dropdown
    id: gsap-version
    attributes:
      label: GSAP Version
      description: Which GSAP version were you using?
      options:
        - "3.14+ (latest)"
        - "3.12"
        - "3.10"
        - "Earlier"
        - "Not sure"

  - type: textarea
    id: context
    attributes:
      label: Additional Context
      description: Any other context (framework, browser, etc.)?
      placeholder: |
        - Using React with useGSAP hook
        - Chrome browser
        - Next.js 14
    validations:
      required: false
