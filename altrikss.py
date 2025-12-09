import tkinter as tk
from tkinter import ttk, messagebox

SAMPLES = [
    [(1, 2, 3), (2, 4, 6), (1, 0, 1)],
    [(1, 0, 0), (0, 1, 0), (1, 1, 0)],
    [(1, 2, 0, 1), (0, 1, -1, 2), (1, 3, -1, 3)],
    [(1, 2, 3), (0, 1, 1)], 
]

def parse_vectors(text: str):
    try:
        parts = [p.strip() for p in text.replace('(', '').replace(')', '').split(';') if p.strip()]
        vecs = [] 
        for p in parts:
            nums = [float(x) for x in p.replace(',', ' ').split() if x.strip()]
            vecs.append(tuple(nums))
        if not vecs:  
            raise ValueError
        lens = {len(v) for v in vecs}
        if len(lens) != 1:
            raise ValueError("Semua vektor harus berdimensi sama")
        return vecs
    except Exception as e:
        raise ValueError("Format input salah. Contoh yang benar: 1,2,3; 2,4,6; 1,0,1") from e

def rank_of_matrix(mat):
    A = [list(map(float, row)) for row in mat]
    m = len(A)
    if m == 0:
        return 0
    n = len(A[0])
    rank = 0
    row = 0
    for col in range(n):
        pivot = row
        while pivot < m and abs(A[pivot][col]) < 1e-9:
            pivot += 1
        if pivot == m:
            continue
        A[row], A[pivot] = A[pivot], A[row]
        pivot_val = A[row][col]
        A[row] = [val / pivot_val for val in A[row]]
        for r in range(m):
            if r != row:
                factor = A[r][col]
                A[r] = [A[r][c] - factor * A[row][c] for c in range(n)]
        row += 1
        rank += 1
        if row == m: 
            break
    return rank

def format_num(x):
    if abs(round(x) - x) < 1e-9:
        return str(int(round(x)))
    return f"{x:.6g}"

def is_independent(vecs):
    if not vecs:
        return True
    dim = len(vecs[0])
    for v in vecs:
        if len(v) != dim:
            raise ValueError("Dimensi vektor beda")
    mat = [[v[j] for v in vecs] for j in range(dim)]
    r = rank_of_matrix(mat)
    return r == len(vecs), r

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Latihan Bebas Linier")
        self.geometry("620x360")
        self.sample_idx = 0
        self.create_widgets()
        self.load_sample()

    def create_widgets(self):
        frm = ttk.Frame(self, padding=12)
        frm.pack(fill='both', expand=True)

        ttk.Label(frm, text="Set vektor (contoh input custom: 1,2,3; 2,4,6; 1,0,1)").pack(anchor='w')

        self.vec_text = tk.Text(frm, height=3, wrap='word')
        self.vec_text.pack(fill='x')

        btn_row = ttk.Frame(frm)
        btn_row.pack(fill='x', pady=8)
        ttk.Button(btn_row, text="Cek", command=self.check_answer).pack(side='left')
        ttk.Button(btn_row, text="Muat Contoh Berikut", command=self.next_sample).pack(side='left', padx=8)
        ttk.Button(btn_row, text="Reset", command=self.reset_input).pack(side='left')
        ttk.Button(btn_row, text="Tampilkan Solusi", command=self.show_solution).pack(side='left', padx=8)

        ttk.Separator(frm).pack(fill='x', pady=6)

        ans_row = ttk.Frame(frm)
        ans_row.pack(fill='x')
        self.choice = tk.StringVar(value="bebas")
        ttk.Radiobutton(ans_row, text="Bebas linier", variable=self.choice, value="bebas").pack(side='left', padx=10)
        ttk.Radiobutton(ans_row, text="Bergantung linier", variable=self.choice, value="bergantung").pack(side='left', padx=10)

        self.result_label = ttk.Label(frm, text="", font=("Segoe UI", 11))
        self.result_label.pack(fill='x', pady=10)

        ttk.Label(frm, text="Penjelasan singkat:").pack(anchor='w')
        self.explain = tk.Text(frm, height=6, wrap='word')
        self.explain.pack(fill='both', expand=True)

    def load_sample(self):
        vecs = SAMPLES[self.sample_idx]
        s = "; ".join(", ".join(map(str, v)) for v in vecs)
        self.vec_text.delete("1.0", tk.END)
        self.vec_text.insert(tk.END, s)
        self.result_label.config(text="")
        self.explain.delete("1.0", tk.END)

    def next_sample(self):
        self.sample_idx = (self.sample_idx + 1) % len(SAMPLES)
        self.load_sample()

    def reset_input(self):
        self.vec_text.delete("1.0", tk.END)
        self.result_label.config(text="")
        self.explain.delete("1.0", tk.END)

    def check_answer(self):
        txt = self.vec_text.get("1.0", tk.END).strip()
        if not txt:
            messagebox.showinfo("Input kosong", "Masukkan set vektor terlebih dahulu.")
            return
        try:
            vecs = parse_vectors(txt)
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return
        try:
            independent, rank = is_independent(vecs)
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return

        user_choice = self.choice.get()
        correct = independent and user_choice == "bebas" or (not independent and user_choice == "bergantung")
        status = "Benar" if correct else "Salah"
        self.result_label.config(text=f"Hasil: {status} — Rank = {rank} — Vektor = {len(vecs)}")
        expl = f"Rank matrix kolom = {rank}.\n"
        if independent:
            expl += "Karena rank == jumlah vektor → bebas linier.\n"
        else:
            expl += "Karena rank < jumlah vektor → bergantung linier.\n"
        expl += "\nKlik 'Tampilkan Solusi' untuk melihat penjelasan lengkap."
        self.explain.delete("1.0", tk.END)
        self.explain.insert(tk.END, expl)

    def show_solution(self):
        txt = self.vec_text.get("1.0", tk.END).strip()
        if not txt:
            messagebox.showinfo("Input kosong", "Masukkan set vektor terlebih dahulu.")
            return
        try:
            vecs = parse_vectors(txt)
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return
        

        dim = len(vecs[0])
        mat = [[v[j] for v in vecs] for j in range(dim)]
        rank = rank_of_matrix(mat)

        sb = []
        sb.append(f"Matriks (vektor sebagai kolom) {len(mat)}x{len(mat[0])}:\n")
        for row in mat:
            sb.append("  " + ", ".join(format_num(x) for x in row) + "\n")
        
        sb.append(f"\nRank = {rank}    Jumlah vektor = {len(vecs)}\n")
        
        if rank == len(vecs):
            sb.append("\n✓ BEBAS LINIER\n")
            sb.append("Karena rank sama dengan jumlah vektor, semua vektor independen.\n")
            sb.append("Artinya: tidak ada kombinasi non-trivial k₁v₁ + k₂v₂ + ... = 0\n")
        else:
            sb.append("\n✗ BERGANTUNG LINIER\n")
            sb.append(f"Karena rank ({rank}) < jumlah vektor ({len(vecs)}).\n")
            sb.append("Artinya: ada kombinasi non-trivial k₁v₁ + k₂v₂ + ... = 0\n")

        sb.append("\nMetode: Eliminasi Gauss pada matriks kolom → hitung rank.\n")
        sb.append("Jika rank = x (jumlah vektor) → bebas. Jika rank < x → bergantung.\n")
        
        self.explain.delete("1.0", tk.END)
        self.explain.insert(tk.END, "".join(sb))

if __name__ == "__main__":
    app = App()
    app.mainloop()