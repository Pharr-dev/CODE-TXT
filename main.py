import sys
import os
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
    QSplitter, QTreeView, QListWidget, 
    QPushButton, QLabel, QCheckBox, QFrame, QListWidgetItem, QLineEdit,
    QFileDialog, QMessageBox, QDialog
)
from PyQt6.QtGui import QFileSystemModel, QCursor, QIcon
from PyQt6.QtCore import Qt

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class SelectedListDialog(QDialog):
    def __init__(self, selected_items):
        super().__init__()
        self.selected_items = selected_items
        self.setWindowTitle("Selected List")
        self.resize(700, 500) 
         
        self.layout = QVBoxLayout(self)

        icon_path = resource_path("icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        self.init_ui()

    def init_ui(self):
        header_label = QLabel("Selected List：")
        self.layout.addWidget(header_label)
        
        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("QListWidget::item { height: 50px; padding: 5px; }")
        
        for path, state in self.selected_items.items():
            if state == Qt.CheckState.Checked:
                filename = os.path.basename(path)
                parent_dir = os.path.basename(os.path.dirname(path))
                
                prefix = "📁 [Folder] " if os.path.isdir(path) else "📄 [File] "
                display_text = f"{prefix}{filename} \n[{parent_dir}] - {path}"
                 
                item = QListWidgetItem(display_text)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Checked)
                item.setData(Qt.ItemDataRole.UserRole, path)
                
                self.list_widget.addItem(item)
            
        self.layout.addWidget(self.list_widget)
        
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
        self.layout.addWidget(close_btn)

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
    
    def scan_directory_structure(self, folder_path):
        valid_exts = ('.py', '.js', '.cpp', '.c', '.java', '.html', '.css', '.txt', 
                      '.cs', '.php', '.h', '.swift', '.kt', '.gd', '.ts', '.json')
        
        results = []
        try:
            for entry in os.scandir(folder_path):
                if entry.is_file():
                    if entry.name.lower().endswith(valid_exts):
                        results.append({'type': 'file', 'path': entry.path, 'name': entry.name})
                
                elif entry.is_dir():
                    if self.has_code_files(entry.path, valid_exts):
                        results.append({'type': 'directory', 'path': entry.path, 'name': entry.name})
        except Exception as e:
            print(f"Scan Error: {e}")
            
        return results

    def has_code_files(self, folder_path, exts):
        for root, dirs, files in os.walk(folder_path):
            for f in files:
                if f.lower().endswith(exts):
                    return True
        return False

    def has_code_files(self, folder_path):
        valid_extensions = ('.py', '.js', '.cpp', '.c', '.java', '.html', '.css', '.txt', 
                            '.cs', '.php', '.h', '.swift', '.kt', '.gd', '.ts', '.json')
        
        for root, dirs, files in os.walk(folder_path):
            for file in files:
                if file.lower().endswith(valid_extensions):
                    return True
        return False

    def on_tree_clicked(self, index):
        path = self.dir_model.filePath(index)
        if not os.path.isdir(path):
            return
        
        if self.on_item_changed_connected:
            self.project_list.itemChanged.disconnect(self.on_item_changed)
            self.on_item_changed_connected = False

        self.project_list.clear()
        self.cb_select_all.setCheckState(Qt.CheckState.Unchecked)
        
        try:
            items = os.listdir(path)
            valid_extensions = ('.py', '.js', '.cpp', '.c', '.java', '.html', '.css', '.txt', '.cs', '.php', '.h', '.swift', '.kt', '.gd', '.ts', '.json') 

            for item in items:
                full_item_path = os.path.join(path, item)
                
                if os.path.isfile(full_item_path):
                    if item.lower().endswith(valid_extensions):
                        self.add_item_to_list(item, full_item_path, is_dir=False)
                
                elif os.path.isdir(full_item_path):
                    if self.has_code_files(full_item_path):
                        display_name = f"📁 [Folder] {item}"
                        self.add_item_to_list(display_name, full_item_path, is_dir=True)
            
            self.project_list.itemChanged.connect(self.on_item_changed)
            self.on_item_changed_connected = True
            
        except Exception as e:
            print(f"Scan Error: {e}")

    def add_item_to_list(self, display_name, full_path, is_dir):
        list_item = QListWidgetItem(display_name)
        list_item.setFlags(list_item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
        
        if full_path in self.checked_projects:
            list_item.setCheckState(self.checked_projects[full_path])
        else:
            list_item.setCheckState(Qt.CheckState.Unchecked)
        
        list_item.setData(Qt.ItemDataRole.UserRole, full_path)
        list_item.setData(Qt.ItemDataRole.UserRole + 1, "directory" if is_dir else "file")
        
        self.project_list.addItem(list_item)

    def on_list_item_clicked(self, item):
        
        local_pos = self.project_list.viewport().mapFromGlobal(QCursor.pos())
        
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
            QMessageBox.warning(self, "Announce", "At least select 1 File or Folder！")
            return

        selected_files = [p for p in selected_paths if os.path.isfile(p)]
        selected_folders = [p for p in selected_paths if os.path.isdir(p)]

        base_export_dir = QFileDialog.getExistingDirectory(self, "Set import target path")
        if not base_export_dir:
            return

        try:
            if selected_files:
                from PyQt6.QtWidgets import QInputDialog
                file_name, ok = QInputDialog.getText(self, 'Name the merged file', 'Enter the Name of .txt file :', text='merged_files')
                
                if ok and file_name:
                    if not file_name.endswith('.txt'):
                        file_name += '.txt'
                    
                    output_file_path = os.path.join(base_export_dir, file_name)
                    
                    with open(output_file_path, 'w', encoding='utf-8') as outfile:
                        for idx, file_path in enumerate(sorted(selected_files), 1):
                            filename = os.path.basename(file_path)
                            outfile.write(f"{filename} :\n")
                            try:
                                with open(file_path, 'r', encoding='utf-8') as infile:
                                    outfile.write(infile.read())
                            except Exception as e:
                                outfile.write(f"(Load Error: {e})")
                            outfile.write("\n\n" + "="*30 + "\n\n")
            for folder_path in selected_folders:
                item_name = os.path.basename(folder_path)
                sub_dirs = [d for d in os.listdir(folder_path) if os.path.isdir(os.path.join(folder_path, d))]
                
                if not sub_dirs:
                    output_file = os.path.join(base_export_dir, f"{item_name}.txt")
                    self.merge_folder_to_txt(folder_path, output_file)
                else:
                    target_dir = os.path.join(base_export_dir, item_name)
                    os.makedirs(target_dir, exist_ok=True)
                    
                    for sub_item in os.listdir(folder_path):
                        sub_path = os.path.join(folder_path, sub_item)
                        if os.path.isdir(sub_path):
                            sub_output_file = os.path.join(target_dir, f"{sub_item}.txt")
                            self.merge_folder_to_txt(sub_path, sub_output_file)

            QMessageBox.information(self, "Successful", "Import Completed！\nIndependent Files was merged，Structure was Imported。")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Import Failed: {e}")
    
    def merge_folder_to_txt(self, folder_path, output_txt_path):
        valid_exts = ('.py', '.js', '.cpp', '.c', '.java', '.html', '.css', '.txt', 
                      '.cs', '.php', '.h', '.swift', '.kt', '.gd', '.ts', '.json')
        
        try:
            with open(output_txt_path, 'w', encoding='utf-8') as outfile:
                file_count = 1
                for root, dirs, files in os.walk(folder_path):
                    for file in sorted(files):
                        if file.lower().endswith(valid_exts):
                            file_full_path = os.path.join(root, file)
                            
                            outfile.write(f"{file} :\n")
                            
                            try:
                                with open(file_full_path, 'r', encoding='utf-8') as infile:
                                    outfile.write(infile.read())
                            except Exception as e:
                                outfile.write(f"(Error reading file: {e})")
                            
                            outfile.write("\n\n")
                            file_count += 1
            return True
        except Exception as e:
            print(f"Merge Folder Failed: {e}")
            return False

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    from PyQt6.QtGui import QFont
    app.setFont(QFont("Consolas", 13))

    window = CodeMergerApp()
    window.show()
    sys.exit(app.exec())