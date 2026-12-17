from PyQt5.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout


class InboxPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("inboxPane")
        self.setFixedWidth(360)
        self.build_ui()

    def build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        heading = QLabel("Inbox")
        heading.setObjectName("paneHeading")
        heading.setContentsMargins(20, 18, 20, 14)
        layout.addWidget(heading)

        messages = (
            ("Dominic Hirthe", "7:33", "Urgent assistance needed: Request for help", "I need your assistance with a wire transfer. Could we have a short call?"),
            ("Angelina Wilderman", "7:10", "Lead gen strategy discussion", "The fresh lead generation strategy is ready for presentation. Are you available today?"),
            ("Gilberto Hackett", "Jul 27", "Project plan discussion", "Let's clarify the project scope and discuss next steps."),
            ("Rolando Rohan", "Jul 23", "New project lead - healthcare app", "A new healthcare app opportunity is ready for review."),
        )
        for index, message in enumerate(messages):
            layout.addWidget(self.make_message_card(*message, selected=index == 0))
        layout.addStretch()

    def make_message_card(self, sender, date, subject, preview, selected=False):
        card = QFrame()
        card.setObjectName("selectedMessage" if selected else "messageCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(6)

        header = QHBoxLayout()
        sender_label = QLabel(sender)
        sender_label.setObjectName("senderName")
        date_label = QLabel(date)
        date_label.setObjectName("mutedText")
        header.addWidget(sender_label)
        header.addStretch()
        header.addWidget(date_label)
        layout.addLayout(header)

        subject_label = QLabel(subject)
        subject_label.setObjectName("messageSubject")
        subject_label.setWordWrap(True)
        layout.addWidget(subject_label)

        preview_label = QLabel(preview)
        preview_label.setObjectName("mutedText")
        preview_label.setWordWrap(True)
        layout.addWidget(preview_label)
        return card
