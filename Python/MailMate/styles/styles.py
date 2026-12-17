def apply_styles(widget):
    widget.setStyleSheet("""
        QWidget#homeWindow {
            background-color: #ffffff;
        }

        QWidget {
            color: #1f2937;
            font-family: "Segoe UI";
            font-size: 13px;
        }

        QFrame#topBar,
        QFrame#assistantHeader {
            background-color: #ffffff;
            border-bottom: 1px solid #e8e5ee;
        }

        QLabel#brand {
            color: #2e2c36;
            font-size: 22px;
            font-weight: 700;
        }

        QFrame#sidebar {
            background-color: #fbfaff;
            border-right: 1px solid #e8e5ee;
        }

        QFrame#inboxPane {
            background-color: #ffffff;
            border-right: 1px solid #e8e5ee;
        }

        QFrame#assistantPanel {
            background-color: #ffffff;
        }

        QLabel#accountName {
            color: #292734;
            font-size: 14px;
            font-weight: 600;
            padding: 8px 0;
        }

        QLabel#paneHeading {
            color: #292734;
            font-size: 17px;
            font-weight: 600;
        }

        QLabel#assistantTitle {
            color: #292734;
            font-size: 15px;
            font-weight: 600;
        }

        QLabel#assistantWelcome {
            color: #302d38;
            font-size: 24px;
            font-weight: 600;
            padding: 20px 0 4px;
        }

        QLabel#senderName,
        QLabel#messageSubject {
            color: #35323d;
            font-weight: 600;
        }

        QLabel#mutedText {
            color: #85818f;
        }

        QPushButton {
            background-color: #ffffff;
            color: #34313c;
            border: 1px solid #e2dfe7;
            border-radius: 8px;
            min-height: 34px;
            padding: 0 12px;
        }

        QPushButton:hover {
            background-color: #f7f5fb;
            border-color: #c9c1d8;
        }

        QPushButton#topBarButton {
            border: none;
            color: #55515e;
            min-height: 34px;
        }

        QPushButton#primaryButton {
            background-color: #38363f;
            color: #ffffff;
            border: none;
            min-height: 42px;
            font-weight: 600;
        }

        QPushButton#primaryButton:hover {
            background-color: #4a4753;
        }

        QPushButton#navButton,
        QPushButton#activeNavButton {
            text-align: left;
            min-height: 38px;
            padding-left: 12px;
        }

        QPushButton#navButton {
            background-color: transparent;
            border-color: transparent;
        }

        QPushButton#activeNavButton {
            background-color: #f4f1f8;
            border-color: #e2dfe7;
            font-weight: 600;
        }

        QFrame#messageCard,
        QFrame#selectedMessage {
            border-bottom: 1px solid #e9e6ed;
        }

        QFrame#selectedMessage {
            background-color: #faf8ff;
            border-left: 3px solid #8b5cf6;
        }

        QPushButton#suggestionButton {
            background-color: #ffffff;
            border: 1px solid #e2dfe7;
            border-radius: 9px;
            min-height: 34px;
        }

        QPushButton#suggestionButton:hover {
            background-color: #f7f3ff;
            border-color: #c6b4f4;
        }

        QTextEdit#draftArea {
            background-color: #ffffff;
            border: 1px solid #e4e1e9;
            border-radius: 10px;
            padding: 12px;
        }

        QTextEdit#composer {
            background-color: #ffffff;
            border: 1px solid #dedbe4;
            border-radius: 10px;
            padding: 10px 12px;
        }

        QTextEdit#composer:focus {
            border-color: #a78bfa;
        }

        QPushButton#redoButton {
            background-color: #ffffff;
            color: #5e5968;
        }

        QPushButton#approveButton {
            background-color: #7c3aed;
            color: #ffffff;
            border-color: #7c3aed;
        }

        QPushButton#approveButton:hover {
            background-color: #6d28d9;
            border-color: #6d28d9;
        }

        QFrame#assistantHeader QPushButton {
            min-width: 34px;
            padding: 0;
        }
    """)