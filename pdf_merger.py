import sys
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QListWidget, QPushButton, QFileDialog, 
                             QMessageBox, QLabel, QAbstractItemView)
from PyQt6.QtCore import Qt
from pypdf import PdfWriter

class PDFMergerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PDF Merger - Drag & Drop")
        self.setGeometry(100, 100, 500, 400)
        self.setAcceptDrops(True) # Mengaktifkan fitur drag & drop pada window utama

        # Layout Utama
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Label Instruksi
        self.label = QLabel("Drag & Drop file PDF ke sini (Urutan sesuai list di bawah):")
        layout.addWidget(self.label)

        # List Widget untuk menampung file
        self.file_list = QListWidget()
        self.file_list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.file_list.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove) # Bisa geser urutan manual
        layout.addWidget(self.file_list)

        # Tombol Aksi
        btn_layout = QHBoxLayout()
        
        self.btn_clear = QPushButton("Hapus List")
        self.btn_clear.clicked.connect(self.clear_list)
        btn_layout.addWidget(self.btn_clear)

        self.btn_remove = QPushButton("Hapus Terpilih")
        self.btn_remove.clicked.connect(self.remove_selected)
        btn_layout.addWidget(self.btn_remove)

        self.btn_merge = QPushButton("MERGE PDF")
        self.btn_merge.setStyleSheet("font-weight: bold; background-color: #4CAF50; color: white;")
        self.btn_merge.clicked.connect(self.merge_pdfs)
        btn_layout.addWidget(self.btn_merge)

        layout.addLayout(btn_layout)

    # --- Logika Drag and Drop ---
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        for f in files:
            if f.lower().endswith('.pdf'):
                self.file_list.addItem(f)
            else:
                print(f"File diabaikan (bukan PDF): {f}")

    # --- Logika Tombol ---
    def clear_list(self):
        self.file_list.clear()

    def remove_selected(self):
        for item in self.file_list.selectedItems():
            self.file_list.takeItem(self.file_list.row(item))

    def merge_pdfs(self):
        count = self.file_list.count()
        if count == 0:
            QMessageBox.warning(self, "Peringatan", "Tidak ada file PDF untuk digabungkan.")
            return

        # Dialog Simpan File
        save_path, _ = QFileDialog.getSaveFileName(self, "Simpan File PDF", "", "PDF Files (*.pdf)")
        
        if save_path:
            if not save_path.endswith('.pdf'):
                save_path += '.pdf'

            merger = PdfWriter()
            try:
                # Loop item di list dan tambahkan ke merger
                for i in range(count):
                    file_path = self.file_list.item(i).text()
                    merger.append(file_path)

                merger.write(save_path)
                merger.close()
                QMessageBox.information(self, "Sukses", f"File berhasil digabungkan di:\n{save_path}")
                self.file_list.clear() # Opsional: bersihkan list setelah sukses
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Gagal menggabungkan PDF:\n{str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PDFMergerApp()
    window.show()
    sys.exit(app.exec())