import sys
import os

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
    QSplitter, QTreeView, QListWidget, 
    QPushButton, QLabel, QCheckBox, QFrame, QListWidgetItem, QLineEdit,
    QFileDialog, QMessageBox, QDialog,
)
from PyQt6.QtGui import QFileSystemModel
from PyQt6.QtCore import Qt

class SelectedListDialog(QDialog):
    def __init__(self, selected_items):
        super().__init__()
        self.selected_items = selected_items
        self.setWindowTitle("Selected List")
        self.resize(700, 500) 
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("Selected List："))
        
        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("QListWidget::item { height: 50px; padding: 5px; }")
        
        for path, state in self.selected_items.items():
            if state == Qt.CheckState.Checked:
                filename = os.path.basename(path)
                parent_dir = os.path.basename(os.path.dirname(path))
                
                display_text = f"{filename} \n[{parent_dir}] - {path}"
                
                item = QListWidgetItem(display_text)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Checked)
                item.setData(Qt.ItemDataRole.UserRole, path)
                
                self.list_widget.addItem(item)
            
        layout.addWidget(self.list_widget)
        
        self.list_widget.itemClicked.connect(self.on_item_clicked)
        self.list_widget.itemChanged.connect(self.on_item_changed)
        
        close_btn = QPushButton("Confirm and Back")
        
        close_btn.setFixedHeight(50) 
        close_btn.setStyleSheet("""
            QPushButton {
                font-size: 16px; 
                font-weight: bold;
                background-color: #3498db; 
                color: white; 
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        
        close_btn.clicked.connect(self.accept)
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

    def on_item_clicked(self, item):
        local_pos = self.list_widget.viewport().mapFromGlobal(QApplication.activeWindow().cursor().pos())
        if local_pos.x() > 30:
            new_state = Qt.CheckState.Unchecked if item.checkState() == Qt.CheckState.Checked else Qt.CheckState.Checked
            item.setCheckState(new_state)

    def on_item_changed(self, item):
        full_path = item.data(Qt.ItemDataRole.UserRole)
        if item.checkState() == Qt.CheckState.Unchecked:
            if full_path in self.selected_items:
                del self.selected_items[full_path]
        else:
            self.selected_items[full_path] = Qt.CheckState.Checked

class CodeMergerApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Code TXT")
        self.resize(1100, 750)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        top_bar = QHBoxLayout()
        self.btn_select_by_ext = QPushButton("Select all the File of Filename Extension in this Folder")

        self.btn_show_selected = QPushButton("Check Selected List")
        self.btn_show_selected.setFixedHeight(40) 
        self.btn_show_selected.setStyleSheet("padding: 0 15px; font-weight: bold;")
        
        top_bar.addWidget(QLabel("Filter:"))
        self.filter_input = QLineEdit(".py") 
        self.filter_input.setFixedWidth(80)
        top_bar.addWidget(self.filter_input)
        top_bar.addWidget(self.btn_select_by_ext)
        top_bar.addStretch() 
        top_bar.addWidget(self.btn_show_selected)
        main_layout.addLayout(top_bar)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        self.left_widget = QWidget()
        left_layout = QVBoxLayout(self.left_widget)
        left_layout.addWidget(QLabel("Folder Path"))
        self.dir_model = QFileSystemModel()
        self.dir_model.setRootPath("") 
        
        self.tree_view = QTreeView()
        self.tree_view.setModel(self.dir_model)
        
        self.tree_view.setIndentation(30)  
        self.tree_view.setStyleSheet("QTreeView::item { height: 35px; }") 
        
        for i in range(1, 4):
            self.tree_view.hideColumn(i)
        left_layout.addWidget(self.tree_view)
        splitter.addWidget(self.left_widget)

        self.right_widget = QWidget()
        right_layout = QVBoxLayout(self.right_widget)
        
        right_header = QHBoxLayout()
        right_header.addWidget(QLabel("File List"))
        right_header.addStretch()
        
        self.cb_select_all = QCheckBox("Select All")
        self.cb_select_all.stateChanged.connect(self.toggle_all_checkboxes)
        right_header.addWidget(self.cb_select_all)
        
        right_layout.addLayout(right_header)
        
        self.project_list = QListWidget()
        
        self.project_list.setStyleSheet("QListWidget::item { height: 35px; }")
        self.project_list.setStyleSheet("QListWidget::item { height: 35px; }")
        
        right_layout.addWidget(self.project_list)
        splitter.addWidget(self.right_widget)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        main_layout.addWidget(splitter)

        footer_layout = QHBoxLayout()
        self.btn_export = QPushButton("Import .txt")
        self.btn_export.setFixedHeight(45)
        self.btn_export.setStyleSheet("background-color: #2ecc71; color: white; font-weight: bold; padding: 0 20px;")
        footer_layout.addStretch()
        footer_layout.addWidget(self.btn_export)
        main_layout.addLayout(footer_layout)

        self.checked_projects = {}
        self.on_item_changed_connected = False

        self.tree_view.clicked.connect(self.on_tree_clicked)
        self.btn_show_selected.clicked.connect(self.show_selected_dialog)
        self.btn_export.clicked.connect(self.export_to_txt)
        self.btn_select_by_ext.clicked.connect(self.select_all_by_ext)
        
        self.project_list.itemClicked.connect(self.on_list_item_clicked)

    def on_tree_clicked(self, index):
        path = self.dir_model.filePath(index)
        if not os.path.isdir(path):
            return
        
        if self.on_item_changed_connected:
            self.project_list.itemChanged.disconnect(self.on_item_changed)
            self.on_item_changed_connected = False

        self.project_list.clear()
        self.cb_select_all.blockSignals(True)
        self.cb_select_all.setCheckState(Qt.CheckState.Unchecked)
        self.cb_select_all.blockSignals(False)
        
        try:
            items = os.listdir(path)
            valid_extensions = ('.py', '.js', '.cpp', '.c', '.java', '.html', '.css', '.txt', '.cs', '.php', '.h', '.swift', '.kt', '.gd', '.ts', '.json') 
                               # ^ Add Filename Extension here

            for item in items:
                full_item_path = os.path.join(path, item)
                if os.path.isfile(full_item_path) and item.lower().endswith(valid_extensions):
                    list_item = QListWidgetItem(item)
                    list_item.setFlags(list_item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                    
                    if full_item_path in self.checked_projects:
                        list_item.setCheckState(self.checked_projects[full_item_path])
                    else:
                        list_item.setCheckState(Qt.CheckState.Unchecked)
                    
                    list_item.setData(Qt.ItemDataRole.UserRole, full_item_path)
                    self.project_list.addItem(list_item)
            
            self.project_list.itemChanged.connect(self.on_item_changed)
            self.on_item_changed_connected = True
            
        except Exception as e:
            print(f"Error Load: {e}")

    def on_list_item_clicked(self, item):
        
        local_pos = self.project_list.viewport().mapFromGlobal(sys.modules['PyQt6.QtGui'].QCursor.pos())
        
        if local_pos.x() > 30:
            new_state = Qt.CheckState.Unchecked if item.checkState() == Qt.CheckState.Checked else Qt.CheckState.Checked
            item.setCheckState(new_state)

    def on_item_changed(self, item):
        full_path = item.data(Qt.ItemDataRole.UserRole)
        state = item.checkState()
        if state == Qt.CheckState.Checked:
            self.checked_projects[full_path] = Qt.CheckState.Checked
        else:
            if full_path in self.checked_projects:
                del self.checked_projects[full_path]

    def toggle_all_checkboxes(self, state):
        for i in range(self.project_list.count()):
            item = self.project_list.item(i)
            item.setCheckState(Qt.CheckState(state))

    def select_all_by_ext(self):
        ext = self.filter_input.text().lower().strip()
        if not ext.startswith('.'):
            ext = '.' + ext
        for i in range(self.project_list.count()):
            item = self.project_list.item(i)
            if item.text().lower().endswith(ext):
                item.setCheckState(Qt.CheckState.Checked)

    def show_selected_dialog(self):
        dialog = SelectedListDialog(self.checked_projects)
        if dialog.exec(): 
            self.refresh_project_list_states()
    
    def refresh_project_list_states(self):
        if self.on_item_changed_connected:
            self.project_list.itemChanged.disconnect(self.on_item_changed)
        
        for i in range(self.project_list.count()):
            item = self.project_list.item(i)
            full_path = item.data(Qt.ItemDataRole.UserRole)
            
            if full_path not in self.checked_projects:
                item.setCheckState(Qt.CheckState.Unchecked)
            else:
                item.setCheckState(Qt.CheckState.Checked)
                
        self.project_list.itemChanged.connect(self.on_item_changed)
        self.on_item_changed_connected = True

    def export_to_txt(self):
        selected_paths = [path for path, state in self.checked_projects.items() if state == Qt.CheckState.Checked]
        if not selected_paths:
            QMessageBox.warning(self, "Announce", "Please select a file！")
            return

        save_path, _ = QFileDialog.getSaveFileName(self, "Import Code", "", "Text Files (*.txt)")
        if not save_path: return

        try:
            with open(save_path, 'w', encoding='utf-8') as outfile:
                for file_path in selected_paths:
                    filename = os.path.basename(file_path)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as infile:
                            content = infile.read()
                        outfile.write(f"{filename} :\n")
                        outfile.write(content)
                        outfile.write("\n\n")
                    except Exception as e:
                        outfile.write(f"{filename} : (Error Load: {e})\n\n")
            QMessageBox.information(self, "Successful", f"Import Completed！Total {len(selected_paths)} Files in .txt。")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Import Failed: {e}")
    

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    from PyQt6.QtGui import QFont
    app.setFont(QFont("Consolas", 13))

    window = CodeMergerApp()
    window.show()
    sys.exit(app.exec())