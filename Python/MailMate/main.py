from PyQt5.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)
from PyQt5.QtCore import Qt
from components.inbox import InboxPanel
from styles.styles import apply_styles


class Home(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("homeWindow")
        self.setWindowTitle("MailMate")
        self.setMinimumSize(1100, 700)
        self.resize(1360, 820)
        self.build_ui()
        apply_styles(self)

    def build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.build_top_bar())

        content = QHBoxLayout()
        content.setContentsMargins(0, 0, 0, 0)
        content.setSpacing(0)
        content.addWidget(self.build_sidebar())
        content.addWidget(InboxPanel())
        content.addWidget(self.build_assistant(), 1)
        layout.addLayout(content, 1)

    def build_top_bar(self):
        bar = QFrame()
        bar.setObjectName("topBar")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(24, 10, 24, 10)

        brand = QLabel("MailMate")
        brand.setObjectName("brand")
        layout.addWidget(brand)
        layout.addStretch()

        for text in ("Search", "Notifications", "Settings"):
            button = QPushButton(text)
            button.setObjectName("topBarButton")
            layout.addWidget(button)
        return bar

    def build_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(230)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(18, 20, 18, 18)
        layout.setSpacing(12)

        account = QLabel("AM    Alex Morgan")
        account.setObjectName("accountName")
        layout.addWidget(account)

        new_letter = QPushButton("＋   New letter")
        new_letter.setObjectName("primaryButton")
        layout.addWidget(new_letter)
        layout.addSpacing(8)

        for text, object_name in (
            ("✉   Inbox", "activeNavButton"),
            ("➤   Sent", "navButton"),
            ("⌄   More", "navButton"),
        ):
            button = QPushButton(text)
            button.setObjectName(object_name)
            layout.addWidget(button)

        layout.addStretch()
        footer = QLabel("MailMate")
        footer.setObjectName("mutedText")
        layout.addWidget(footer)
        return sidebar

    def build_assistant(self):
        panel = QFrame()
        panel.setObjectName("assistantPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QFrame()
        header.setObjectName("assistantHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(22, 12, 18, 12)
        title = QLabel("✦   AI assistant")
        title.setObjectName("assistantTitle")
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(QPushButton("•••"))
        header_layout.addWidget(QPushButton("×"))
        layout.addWidget(header)

        content = QVBoxLayout()
        content.setContentsMargins(24, 24, 24, 16)
        content.setSpacing(12)

        welcome = QLabel("Your email copilot")
        welcome.setObjectName("assistantWelcome")
        welcome.setAlignment(Qt.AlignCenter)
        content.addWidget(welcome)

        introduction = QLabel("Choose a task or ask me to help with this email.")
        introduction.setObjectName("mutedText")
        introduction.setAlignment(Qt.AlignCenter)
        content.addWidget(introduction)
        content.addSpacing(8)

        suggestion_rows = (
            ("Organize my inbox", "Draft a reply", "Schedule follow-ups"),
            ("Summarize important emails", "Create tasks"),
        )
        for suggestions in suggestion_rows:
            row = QHBoxLayout()
            row.setSpacing(8)
            for text in suggestions:
                button = QPushButton(text)
                button.setObjectName("suggestionButton")
                button.clicked.connect(
                    lambda checked=False, prompt=text: self.inputBox.setPlainText(prompt)
                )
                row.addWidget(button)
            row.addStretch()
            content.addLayout(row)

        self.outputBox = QTextEdit()
        self.outputBox.setObjectName("draftArea")
        self.outputBox.setPlaceholderText("Your AI draft or email summary will appear here.")
        content.addWidget(self.outputBox, 1)

        actions = QHBoxLayout()
        self.redoButton = QPushButton("Redo")
        self.redoButton.setObjectName("redoButton")
        self.redoButton.clicked.connect(self.button_click)
        self.approveButton = QPushButton("Approve")
        self.approveButton.setObjectName("approveButton")
        self.approveButton.clicked.connect(self.button_click)
        actions.addStretch()
        actions.addWidget(self.redoButton)
        actions.addWidget(self.approveButton)
        content.addLayout(actions)

        self.inputBox = QTextEdit()
        self.inputBox.setObjectName("composer")
        self.inputBox.setPlaceholderText("Write a message or ask AI...")
        self.inputBox.setFixedHeight(58)
        content.addWidget(self.inputBox)

        layout.addLayout(content, 1)
        return panel

    def button_click(self):
        pass


if __name__ == "__main__":
    app = QApplication([])
    window = Home()
    window.show()
    app.exec_()
