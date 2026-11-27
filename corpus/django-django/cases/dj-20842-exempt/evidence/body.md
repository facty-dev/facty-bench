#### Trac ticket number

[ticket-36933](https://code.djangoproject.com/ticket/36933)

#### Branch description

Changes the django-admin icons used as yes-icons to rectangular ones to help with dichromatic viewing deficiency. See the issue discussion, this is the implementation of my suggestion.

I did my best to follow the README for changing icons instructions to a tee.

#### AI Assistance Disclosure (REQUIRED)

- [x] **No AI tools were used** in preparing this PR.
- [ ] **If AI tools were used**, I have disclosed which ones, and fully reviewed and verified their output.

#### Checklist
- [x] This PR follows the [contribution guidelines](https://docs.djangoproject.com/en/stable/internals/contributing/writing-code/submitting-patches/).
- [x] This PR **does not** disclose a security vulnerability (see [vulnerability reporting](https://docs.djangoproject.com/en/stable/internals/security/)).
- [x] This PR targets the `main` branch. <!-- Backports will be evaluated and done by mergers, when necessary. -->
- [x] The commit message is written in past tense, mentions the ticket number, and ends with a period.
- [x] I have checked the "Has patch" ticket flag in the Trac system.
- [x] I have added or updated relevant tests.
- [x] I have added or updated relevant docs, including release notes if applicable.
- [x] I have attached screenshots in both light and dark modes for any UI changes.

### Screenshots

##### Light mode

<img width="1201" height="718" alt="image" src="https://github.com/user-attachments/assets/93635609-9b55-49e7-a583-9a1700c03638" />

##### Dark mode

<img width="1201" height="718" alt="image" src="https://github.com/user-attachments/assets/aeaefa84-50bb-4d58-9c5c-125039bcd3b0" />

### Notes

`width` and `height` of the box are set to 14 instead of 13 and the viewBox-size were edited because the horizontal alignment of the icons was very off otherwise, looking horrible in tabular layouts. See close-up below, which is box-width = 14 and adjusted view-box size. Without those adjustments, the check-box was moved too far to the right.

<img width="377" height="702" alt="image" src="https://github.com/user-attachments/assets/fdaccb53-800f-4f04-9424-ec501bab7dca" />
