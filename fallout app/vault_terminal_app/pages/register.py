"""
RegisterPage: multi-step reservation form + G.O.A.T. quiz + assignment view.
This module contains the full RegisterPage class ported from the original single-file app.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget, QLabel, QPushButton,
    QLineEdit, QTextEdit, QMessageBox, QFrame
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from collections import Counter
from ..resources import goat_questions, role_mapping
from ..styles import ACCENT_YELLOW

class RegisterPage(QWidget):
    def __init__(self, font_family=None):
        super().__init__()
        self.font_family = font_family
        self.vaults = ["Vault 33", "Vault 32", "Vault 31", "Vault 4", "Vault 101"]
        self.user_data = {}
        self.skills = []
        self.stack = QStackedWidget()
        self.stack.addWidget(self._build_vault_selection())
        self.stack.addWidget(self._build_reservation_form())
        self.stack.addWidget(self._build_goat_quiz())
        self.stack.addWidget(self._build_assignment_view())

        layout = QVBoxLayout()
        layout.addWidget(self.stack)
        self.setLayout(layout)

        self.selected_vault = None
        self.form_steps = [("Email", "email"), ("Full Name", "full_name"),
                           ("DOB (DD/MM/YYYY)", "dob"), ("Family Size", "family_size"),
                           ("Phone", "phone")]
        self.current_form_index = 0

    def _styled_label(self, text, size=12, bold=False):
        lbl = QLabel(text)
        font = QFont(self.font_family or "VT323", size)
        font.setBold(bold)
        lbl.setFont(font)
        lbl.setStyleSheet(f"color: {ACCENT_YELLOW};")
        return lbl

    def _build_vault_selection(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(20, 20, 20, 20)

        header = self._styled_label("ROBCO INDUSTRIES (TM) TERMLINK PROTOCOL", size=14, bold=True)
        layout.addWidget(header)

        sub = self._styled_label("--- RESERVE YOUR SPOT ---", size=12, bold=True)
        sub.setStyleSheet("margin-bottom: 12px; color: rgba(255,213,44,0.95);")
        layout.addWidget(sub)

        instruct = QLabel("PLEASE SELECT A VAULT:")
        instruct.setStyleSheet("color: rgba(255,213,44,0.9);")
        layout.addWidget(instruct)

        for v in self.vaults:
            btn = QPushButton(f">  {v}")
            btn.setObjectName("vaultButton")
            btn.setFlat(True)
            btn.clicked.connect(lambda checked, vault=v: self._on_vault_selected(vault))
            btn.setStyleSheet("color: rgba(255,213,44,0.95); text-align:left; padding:6px;")
            layout.addWidget(btn)
        layout.addStretch(1)
        return w

    def _build_reservation_form(self):
        w = QWidget()
        self.res_layout = QVBoxLayout(w)
        self.res_layout.setContentsMargins(20, 20, 20, 20)
        self.res_layout.setSpacing(12)

        self.res_title = self._styled_label("", size=16, bold=True)
        self.res_layout.addWidget(self.res_title)

        back_btn = QPushButton("<< ABORT SEQUENCE")
        back_btn.setFlat(True)
        back_btn.setObjectName("navButton")
        back_btn.clicked.connect(self._back_to_vaults)
        back_btn.setStyleSheet("color: rgba(255,213,44,0.95);")
        self.res_layout.addWidget(back_btn)

        self.form_label = QLabel("")
        self.input_field = QLineEdit()
        self.input_field.returnPressed.connect(self._on_form_next)

        self.next_btn = QPushButton("PROCESS INPUT")
        self.next_btn.setObjectName("actionButton")
        self.next_btn.clicked.connect(self._on_form_next)
        self.next_btn.setStyleSheet("padding:6px; color: #111; background: #ffd52c;")

        self.res_layout.addWidget(self.form_label)
        self.res_layout.addWidget(self.input_field)
        self.res_layout.addWidget(self.next_btn)

        self.verify_box = QTextEdit()
        self.verify_box.setReadOnly(True)
        self.verify_box.setVisible(False)
        self.res_layout.addWidget(self.verify_box)

        verify_buttons = QWidget()
        vb_layout = QHBoxLayout(verify_buttons)
        vb_layout.setContentsMargins(0, 0, 0, 0)
        self.edit_btn = QPushButton("[ EDIT DATA ]")
        self.edit_btn.setObjectName("navButton")
        self.edit_btn.clicked.connect(self._edit_info)
        self.edit_btn.setStyleSheet("color: rgba(255,213,44,0.95);")

        self.confirm_btn = QPushButton("[ INITIATE G.O.A.T. ]")
        self.confirm_btn.setObjectName("actionButton")
        self.confirm_btn.clicked.connect(self._confirm_and_start_goat)
        self.confirm_btn.setStyleSheet("padding:6px; color: #111; background: #ffd52c;")

        vb_layout.addWidget(self.edit_btn)
        vb_layout.addWidget(self.confirm_btn)

        self.verify_buttons_widget = verify_buttons
        self.verify_buttons_widget.setVisible(False)
        self.res_layout.addWidget(verify_buttons)
        self.res_layout.addStretch(1)
        return w

    def _build_goat_quiz(self):
        w = QWidget()
        self.goat_layout = QVBoxLayout(w)
        self.goat_layout.setContentsMargins(20, 20, 20, 20)
        self.goat_layout.setSpacing(12)

        q_header = QLabel("G.O.A.T. SKILLS ASSESSMENT")
        q_header.setStyleSheet("font-weight: bold; font-size: 18pt; color: rgba(255,213,44,0.95);")
        self.goat_layout.addWidget(q_header)

        self.goat_question_label = QLabel("")
        self.goat_question_label.setWordWrap(True)
        self.goat_question_label.setStyleSheet("font-size: 15pt; color: rgba(255,213,44,0.95); margin-bottom: 10px;")
        self.goat_layout.addWidget(self.goat_question_label)

        self.answer_buttons = []
        for i in range(4):
            btn = QPushButton("")
            btn.setObjectName("vaultButton")
            btn.clicked.connect(lambda checked, idx=i: self._on_goat_answer(idx))
            btn.setStyleSheet("color: rgba(255,213,44,0.95); padding:6px; text-align:left;")
            self.goat_layout.addWidget(btn)
            self.answer_buttons.append(btn)

        self.goat_progress = QLabel("")
        self.goat_progress.setAlignment(Qt.AlignRight)
        self.goat_layout.addWidget(self.goat_progress)
        self.goat_layout.addStretch(1)
        return w

    def _build_assignment_view(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(16)

        self.assignment_title = QLabel("EVALUATION COMPLETE")
        self.assignment_title.setStyleSheet("font-weight: bold; font-size: 25pt; color: rgba(255,213,44,0.95);")
        layout.addWidget(self.assignment_title)

        self.assignment_text = QLabel("")
        self.assignment_text.setWordWrap(True)
        self.assignment_text.setStyleSheet("font-size: 21pt; color: rgba(255,213,44,0.9);")
        layout.addWidget(self.assignment_text)

        done_btn = QPushButton("[ TERMINATE SESSION ]")
        done_btn.setObjectName("actionButton")
        done_btn.clicked.connect(self._finish_registration)
        done_btn.setStyleSheet("padding:6px; color: #111; background: #ffd52c;")
        layout.addWidget(done_btn)

        layout.addStretch(1)
        return w

    # --- Logic ---
    def _on_vault_selected(self, vault_name):
        self.selected_vault = vault_name
        self.user_data = {"Vault": vault_name}
        self.current_form_index = 0
        self.verify_box.clear()
        self.verify_box.setVisible(False)
        self.verify_buttons_widget.setVisible(False)
        self._show_form_step()
        self.stack.setCurrentIndex(1)

    def _back_to_vaults(self):
        self.selected_vault = None
        self.user_data = {}
        self.skills = []
        self.stack.setCurrentIndex(0)

    def _show_form_step(self):
        if self.current_form_index >= len(self.form_steps):
            self._populate_verify()
            return
        label_text, key = self.form_steps[self.current_form_index]
        self.res_title.setText(f"Target: {self.selected_vault}")
        self.form_label.setText(f"ENTER {label_text.upper()}:")
        self.input_field.setText(self.user_data.get(key, ""))
        self.input_field.setPlaceholderText(f"{label_text}...")
        self.input_field.setFocus()
        self.verify_box.setVisible(False)
        self.verify_buttons_widget.setVisible(False)
        self.input_field.setVisible(True)
        self.next_btn.setVisible(True)

    def _on_form_next(self):
        if self.current_form_index < len(self.form_steps):
            _, key = self.form_steps[self.current_form_index]
            value = self.input_field.text().strip()
            if value == "":
                QMessageBox.warning(self, "ERROR", "INPUT REQUIRED.")
                return
            self.user_data[key] = value
            self.current_form_index += 1
            self._show_form_step()
        else:
            self._populate_verify()

    def _populate_verify(self):
        self.input_field.setVisible(False)
        self.next_btn.setVisible(False)
        items = [f"{k.ljust(20)} : {v}" for k, v in self.user_data.items()]
        self.verify_box.setPlainText("\n".join(items))
        self.verify_box.setVisible(True)
        self.verify_buttons_widget.setVisible(True)
        self.verify_box.setFocus()

    def _edit_info(self):
        self.current_form_index = 0
        self._show_form_step()

    def _confirm_and_start_goat(self):
        self.skills = []
        self.goat_index = 0
        self._show_goat_question()
        self.stack.setCurrentIndex(2)

    def _show_goat_question(self):
        if self.goat_index >= len(goat_questions):
            self._complete_goat_and_assign_role()
            return
        q = goat_questions[self.goat_index]
        self.goat_question_label.setText(f"QUERY {self.goat_index + 1}:\n{q['question']}")
        for i, (ans_text, _) in enumerate(q["answers"]):
            self.answer_buttons[i].setText(f"{i+1}. {ans_text}")
            self.answer_buttons[i].setEnabled(True)
            self.answer_buttons[i].setVisible(True)
        for j in range(len(q["answers"]), 4):
            self.answer_buttons[j].setVisible(False)
        self.goat_progress.setText(f"STATUS: {self.goat_index + 1}/{len(goat_questions)}")

    def _on_goat_answer(self, idx):
        q = goat_questions[self.goat_index]
        _, skill = q["answers"][idx]
        self.skills.append(skill)
        for btn in self.answer_buttons:
            btn.setEnabled(False)
        self.goat_index += 1
        QTimer.singleShot(200, self._show_goat_question)

    def _complete_goat_and_assign_role(self):
        if not self.skills:
            assigned_role = "Waste Lad"
            top_skill = "None"
        else:
            counts = Counter(self.skills)
            top_skill, _ = counts.most_common(1)[0]
            assigned_role = role_mapping.get(top_skill, "Dweller")

        lines = [
            f"VAULT ASSIGNMENT: {self.user_data.get('Vault', 'N/A')}",
            "-" * 30,
            f"SUBJECT: {self.user_data.get('full_name', 'Unknown')}",
            f"PRIMARY APTITUDE: {top_skill.upper()}",
            "-" * 30,
            f"ASSIGNED ROLE: {assigned_role.upper()}",
            "",
            "Have a safe and productive day."
        ]
        self.assignment_text.setText("\n".join(lines))
        self.stack.setCurrentIndex(3)

    def _finish_registration(self):
        self.user_data = {}
        self.skills = []
        self.selected_vault = None
        self.current_form_index = 0
        self.stack.setCurrentIndex(0)
        main = self.window()
        if hasattr(main, "_reset_to_home"):
            main._reset_to_home()