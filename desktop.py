"""Interface locale Windows, sans serveur ni dépendance externe."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from prospector import connect, search, save, exclude, export
from qualification import score
from workspace import attach
from profiles import initialize as initialize_profiles, enrich, record_website
from tkinter import simpledialog

def main():
    root = tk.Tk()
    root.title("DIGITALPROSPECTOR — Prospection B2B")
    root.geometry("1000x600")
    folder = Path.home() / "DigitalProspector"
    folder.mkdir(exist_ok=True)
    db = connect(folder / "prospects.sqlite3")
    initialize_profiles(db)
    pool = ThreadPoolExecutor(max_workers=1)
    query, activity, city = (tk.StringVar() for _ in range(3))
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both",expand=True)
    prospects = ttk.Frame(notebook)
    notebook.add(prospects,text="Prospects")
    bar = ttk.Frame(prospects, padding=10)
    bar.pack(fill="x")
    for label, var in (("Recherche",query),("Code NAF cible",activity),("Ville cible",city)):
        ttk.Label(bar,text=label).pack(side="left")
        ttk.Entry(bar,textvariable=var,width=20).pack(side="left",padx=4)
    filters=ttk.Frame(prospects,padding=10)
    filters.pack(fill="x")
    department=tk.StringVar()
    page=tk.IntVar(value=1)
    ttk.Label(filters,text="Département").pack(side="left")
    ttk.Entry(filters,textvariable=department,width=8).pack(side="left")
    ttk.Label(filters,text="Page").pack(side="left")
    ttk.Spinbox(filters,from_=1,to=100,textvariable=page,width=5).pack(side="left")
    table = ttk.Treeview(prospects,columns=("siren","name","city","activity","score"),show="headings")
    for key,label in zip(table["columns"],("SIREN","Entreprise","Ville","NAF","Score /100")):
        table.heading(key,text=label)
        table.column(key,width=100 if key!="name" else 350)
    table.pack(fill="both",expand=True,padx=10,pady=10)
    def refresh():
        table.delete(*table.get_children())
        rows = [dict(r) for r in db.execute("SELECT * FROM leads")]
        rows.sort(key=lambda r:score(r,activity.get(),city.get())[0],reverse=True)
        for r in rows:
            table.insert("", "end",iid=r["siren"],values=(r["siren"],r["name"],r["city"],r["activity"],score(r,activity.get(),city.get())[0]))
    def poll(future):
        if not future.done():
            root.after(100,lambda:poll(future))
            return
        try:
            rows=future.result()
            n=save(db,rows)
            enrich(db,rows)
            refresh()
            messagebox.showinfo("Recherche",f"{n} entreprises ajoutées")
        except Exception as exc:
            messagebox.showerror("Recherche",str(exc))
        finally:
            button.configure(state="normal")
    def start():
        try:
            args=(query.get(),page.get(),department.get(),activity.get())
        except tk.TclError:
            messagebox.showerror("Recherche","Page invalide")
            return
        button.configure(state="disabled")
        poll(pool.submit(search,*args))
    button=ttk.Button(bar,text="Rechercher",command=start)
    button.pack(side="left")
    actions=ttk.Frame(prospects,padding=10)
    actions.pack(fill="x")
    def remove():
        ids=table.selection()
        if ids and messagebox.askyesno("Opposition","Exclure définitivement ces entreprises des futurs imports ?"):
            for siren in ids:
                exclude(db,siren)
            refresh()
    def save_csv():
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV","*.csv")])
        if path:
            try:
                export(db,path)
            except OSError as exc:
                messagebox.showerror("Export",str(exc))
    ttk.Button(actions,text="Recalculer les scores",command=refresh).pack(side="left")
    ttk.Button(actions,text="Exclure",command=remove).pack(side="left")
    ttk.Button(actions,text="Exporter CSV",command=save_csv).pack(side="left")
    def profile():
        ids=table.selection()
        if len(ids)!=1:
            messagebox.showinfo("Fiche","Sélectionnez une entreprise")
            return
        siren=ids[0]
        row=db.execute("SELECT * FROM profiles WHERE siren=?",(siren,)).fetchone()
        info="\n".join(f"{k}: {row[k] or 'Non renseigné'}" for k in row.keys()) if row else "Aucun enrichissement"
        if messagebox.askyesno("Fiche entreprise",info+"\n\nRenseigner un site vérifié manuellement ?"):
            url=simpledialog.askstring("Site","URL officielle vérifiée")
            if not url:
                return
            source=simpledialog.askstring("Provenance","Source de la vérification")
            if source:
                try:
                    record_website(db,siren,url,source)
                except ValueError as exc:
                    messagebox.showerror("Fiche",str(exc))
    ttk.Button(actions,text="Fiche enrichie",command=profile).pack(side="left")
    def close():
        pool.shutdown(wait=False,cancel_futures=True)
        db.close()
        root.destroy()
    attach(notebook,db,table.selection)
    root.protocol("WM_DELETE_WINDOW",close)
    refresh()
    root.mainloop()

if __name__=="__main__":
    main()
