"""
Interface Gráfica para o Gerenciador de Senhas
Desenvolvido com tkinter para uma experiência visual moderna e intuitiva.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import os
from password_manager.storage import Storage
from password_manager.crypto import CryptoManager


class PasswordManagerGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🔐 Gerenciador de Senhas")
        self.root.geometry("800x600")
        self.root.configure(bg='#2c3e50')
        
        self.setup_styles()
        
        self.storage = None
        self.crypto = None
        self.db_path = "vault.db"
        
        if self.vault_exists_and_initialized():
            self.show_login_screen()
        else:
            self.show_init_screen()
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Title.TLabel', 
                       font=('Arial', 16, 'bold'),
                       background='#2c3e50',
                       foreground='#ecf0f1')
        
        style.configure('Subtitle.TLabel',
                       font=('Arial', 12),
                       background='#2c3e50',
                       foreground='#bdc3c7')
        
        # Configuração base para todos os botões
        style.configure('Modern.TButton',
                       font=('Arial', 10, 'bold'),
                       padding=(15, 8),
                       width=15)
        
        style.configure('Success.TButton',
                       font=('Arial', 10, 'bold'),
                       padding=(15, 8),
                       width=15,
                       background='#27ae60',
                       foreground='white')
        
        style.configure('Danger.TButton',
                       font=('Arial', 10, 'bold'),
                       padding=(15, 8),
                       width=15,
                       background='#e74c3c',
                       foreground='white')
        
        style.configure('Info.TButton',
                       font=('Arial', 10, 'bold'),
                       padding=(15, 8),
                       width=15,
                       background='#3498db',
                       foreground='white')
        
        # Estilo para botões pequenos (ações)
        style.configure('Action.TButton',
                       font=('Arial', 9, 'bold'),
                       padding=(10, 6),
                       width=12)
        
        # Estilo para botões de formulário
        style.configure('Form.TButton',
                       font=('Arial', 10, 'bold'),
                       padding=(12, 8),
                       width=12)
    
    def vault_exists_and_initialized(self):
        if not os.path.exists(self.db_path):
            return False
        
        try:
            temp_storage = Storage(self.db_path)
            salt = temp_storage.get_salt()
            temp_storage.close()
            return salt is not None
        except Exception:
            return False
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def toggle_password_visibility(self):
        if self.show_password_var.get():
            self.master_password_entry.config(show='')
        else:
            self.master_password_entry.config(show='*')
    
    def toggle_confirm_visibility(self):
        if self.show_confirm_var.get():
            self.confirm_password_entry.config(show='')
        else:
            self.confirm_password_entry.config(show='*')
    
    def show_init_screen(self):
        self.clear_window()
        
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(expand=True, fill='both', padx=50, pady=50)
        
        title_label = ttk.Label(main_frame, 
                               text="🔐 Bem-vindo ao Gerenciador de Senhas",
                               style='Title.TLabel')
        title_label.pack(pady=(0, 20))
        
        subtitle_label = ttk.Label(main_frame,
                                  text="Configure sua senha-mestra para criar o cofre seguro",
                                  style='Subtitle.TLabel')
        subtitle_label.pack(pady=(0, 10))
        
        tips_label = ttk.Label(main_frame,
                              text="💡 Dica: Use uma senha forte com pelo menos 8 caracteres,\nincluindo letras, números e símbolos",
                              style='Subtitle.TLabel',
                              font=('Arial', 10))
        tips_label.pack(pady=(0, 20))
        
        form_frame = tk.Frame(main_frame, bg='#34495e', relief='raised', bd=2)
        form_frame.pack(pady=20, padx=20, fill='x')
        
        tk.Label(form_frame, text="Senha-mestra:", 
                font=('Arial', 12, 'bold'),
                bg='#34495e', fg='#ecf0f1').pack(pady=(20, 5))
        
        password_frame = tk.Frame(form_frame, bg='#34495e')
        password_frame.pack(pady=(0, 10))
        
        self.master_password_entry = tk.Entry(password_frame, show='*', 
                                             font=('Arial', 12),
                                             width=25)
        self.master_password_entry.pack(side='left', padx=(0, 5))
        
        self.show_password_var = tk.BooleanVar()
        show_password_check = tk.Checkbutton(password_frame, 
                                           text="👁️",
                                           variable=self.show_password_var,
                                           command=self.toggle_password_visibility,
                                           bg='#34495e', fg='#ecf0f1',
                                           selectcolor='#34495e')
        show_password_check.pack(side='left')
        
        tk.Label(form_frame, text="Confirmar senha:", 
                font=('Arial', 12, 'bold'),
                bg='#34495e', fg='#ecf0f1').pack(pady=(10, 5))
        
        confirm_frame = tk.Frame(form_frame, bg='#34495e')
        confirm_frame.pack(pady=(0, 20))
        
        self.confirm_password_entry = tk.Entry(confirm_frame, show='*',
                                              font=('Arial', 12),
                                              width=25)
        self.confirm_password_entry.pack(side='left', padx=(0, 5))
        
        self.show_confirm_var = tk.BooleanVar()
        show_confirm_check = tk.Checkbutton(confirm_frame, 
                                          text="👁️",
                                          variable=self.show_confirm_var,
                                          command=self.toggle_confirm_visibility,
                                          bg='#34495e', fg='#ecf0f1',
                                          selectcolor='#34495e')
        show_confirm_check.pack(side='left')
        
        create_button = ttk.Button(form_frame, 
                                  text="🔒 Criar Cofre",
                                  style='Success.TButton',
                                  command=self.create_vault)
        create_button.pack(pady=(0, 20))
        
        self.master_password_entry.focus()
        self.root.bind('<Return>', lambda e: self.create_vault())
    
    def show_login_screen(self):
        self.clear_window()
        
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(expand=True, fill='both', padx=50, pady=50)
        
        title_label = ttk.Label(main_frame,
                               text="🔐 Acesso ao Cofre",
                               style='Title.TLabel')
        title_label.pack(pady=(0, 20))
        
        subtitle_label = ttk.Label(main_frame,
                                  text="Digite sua senha-mestra para acessar suas senhas",
                                  style='Subtitle.TLabel')
        subtitle_label.pack(pady=(0, 30))
        
        form_frame = tk.Frame(main_frame, bg='#34495e', relief='raised', bd=2)
        form_frame.pack(pady=20, padx=20, fill='x')
        
        tk.Label(form_frame, text="Senha-mestra:",
                font=('Arial', 12, 'bold'),
                bg='#34495e', fg='#ecf0f1').pack(pady=(20, 5))
        
        self.login_password_entry = tk.Entry(form_frame, show='*',
                                            font=('Arial', 12),
                                            width=30)
        self.login_password_entry.pack(pady=(0, 20))
        
        button_frame = tk.Frame(form_frame, bg='#34495e')
        button_frame.pack(pady=(0, 20))
        
        # Centralizando os botões de login
        button_container = tk.Frame(button_frame, bg='#34495e')
        button_container.pack(expand=True)
        
        login_button = ttk.Button(button_container,
                                 text="🔓 Entrar",
                                 style='Success.TButton',
                                 command=self.login)
        login_button.pack(side='left', padx=10)
        
        reset_button = ttk.Button(button_container,
                                 text="🔄 Resetar Cofre",
                                 style='Danger.TButton',
                                 command=self.reset_vault)
        reset_button.pack(side='left', padx=10)
        
        self.login_password_entry.focus()
        self.root.bind('<Return>', lambda e: self.login())
    
    def create_vault(self):
        password = self.master_password_entry.get()
        confirm = self.confirm_password_entry.get()
        
        if not password:
            messagebox.showerror("Erro", "Por favor, digite uma senha-mestra!")
            return
        
        if len(password) < 8:
            messagebox.showerror("Erro", "A senha deve ter pelo menos 8 caracteres!")
            return
        
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        
        if not (has_upper and has_lower and has_digit):
            messagebox.showwarning("Senha Fraca", 
                                 "Recomendamos uma senha com:\n" +
                                 "• Letras maiúsculas e minúsculas\n" +
                                 "• Números\n" +
                                 "• Símbolos especiais\n\n" +
                                 "Deseja continuar mesmo assim?")
        
        if password != confirm:
            messagebox.showerror("Erro", "As senhas não coincidem!")
            return
        
        try:
            self.storage = Storage(self.db_path)
            salt = CryptoManager.generate_salt()
            self.crypto = CryptoManager(password, salt)
            self.storage.init_vault(salt)
            
            messagebox.showinfo("Sucesso", "Cofre criado com sucesso!")
            self.show_main_screen()
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao criar cofre: {str(e)}")
    
    def login(self):
        password = self.login_password_entry.get()
        
        if not password:
            messagebox.showerror("Erro", "Por favor, digite sua senha-mestra!")
            return
        
        try:
            self.storage = Storage(self.db_path)
            salt = self.storage.get_salt()
            
            if not salt:
                messagebox.showerror("Erro", "Cofre não encontrado!")
                return
            
            self.crypto = CryptoManager(password, salt)
            
            accounts = self.storage.get_all_accounts()
            if accounts:
                first_account = accounts[0]
                try:
                    self.crypto.decrypt(first_account[2])
                except:
                    messagebox.showerror("Erro", "Senha-mestra incorreta!")
                    return
            
            messagebox.showinfo("Sucesso", "Login realizado com sucesso!")
            self.show_main_screen()
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao fazer login: {str(e)}")
    
    def reset_vault(self):
        result = messagebox.askyesno("Confirmar Reset", 
                                   "⚠️ ATENÇÃO: Isso apagará TODAS as suas senhas!\n\n"
                                   "Tem certeza que deseja resetar o cofre?")
        if result:
            try:
                if os.path.exists(self.db_path):
                    os.remove(self.db_path)
                messagebox.showinfo("Reset", "Cofre resetado com sucesso!")
                self.show_init_screen()
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao resetar cofre: {str(e)}")
    
    def show_main_screen(self):
        self.clear_window()
        
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        header_frame = tk.Frame(main_frame, bg='#34495e', relief='raised', bd=2)
        header_frame.pack(fill='x', pady=(0, 10))
        
        title_label = ttk.Label(header_frame,
                               text="🔐 Suas Contas Seguras",
                               style='Title.TLabel')
        title_label.pack(pady=10)
        
        button_frame = tk.Frame(main_frame, bg='#2c3e50')
        button_frame.pack(fill='x', pady=(0, 10))
        
        # Frame para botões da esquerda
        left_buttons = tk.Frame(button_frame, bg='#2c3e50')
        left_buttons.pack(side='left')
        
        add_button = ttk.Button(left_buttons,
                               text="➕ Adicionar Conta",
                               style='Success.TButton',
                               command=self.add_account)
        add_button.pack(side='left', padx=(0, 10))
        
        refresh_button = ttk.Button(left_buttons,
                                  text="🔄 Atualizar",
                                  style='Modern.TButton',
                                  command=self.refresh_accounts)
        refresh_button.pack(side='left', padx=(0, 10))
        
        # Frame para botões da direita
        right_buttons = tk.Frame(button_frame, bg='#2c3e50')
        right_buttons.pack(side='right')
        
        logout_button = ttk.Button(right_buttons,
                                 text="🚪 Sair",
                                 style='Danger.TButton',
                                 command=self.logout)
        logout_button.pack(side='right')
        
        list_frame = tk.Frame(main_frame, bg='#34495e', relief='raised', bd=2)
        list_frame.pack(fill='both', expand=True)
        
        columns = ('Conta', 'Usuário', 'Ações')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        self.tree.heading('Conta', text='🏢 Conta')
        self.tree.heading('Usuário', text='👤 Usuário')
        self.tree.heading('Ações', text='⚙️ Ações')
        
        self.tree.column('Conta', width=200)
        self.tree.column('Usuário', width=200)
        self.tree.column('Ações', width=150)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side='left', fill='both', expand=True, padx=10, pady=10)
        scrollbar.pack(side='right', fill='y', pady=10)
        
        self.tree.bind('<Double-1>', self.view_account)
        self.refresh_accounts()
    
    def refresh_accounts(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            accounts = self.storage.get_all_accounts()
            for account in accounts:
                account_name, encrypted_username, encrypted_password = account
                
                decrypted_account = account_name
                
                if isinstance(encrypted_username, str):
                    encrypted_username = encrypted_username.encode()
                
                decrypted_username = self.crypto.decrypt(encrypted_username)
                
                self.tree.insert('', 'end', values=(
                    decrypted_account,
                    decrypted_username,
                    "👁️ Ver | ✏️ Editar | 🗑️ Excluir"
                ), tags=(account_name,))
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar contas: {str(e)}")
    
    def add_account(self):
        self.show_account_form()
    
    def view_account(self, event):
        selection = self.tree.selection()
        if not selection:
            return
        
        item = self.tree.item(selection[0])
        account_id = self.tree.item(selection[0])['tags'][0]
        
        try:
            account = self.storage.get_account(account_id)
            
            if account:
                account_name, encrypted_username, encrypted_password = account
                
                decrypted_account = account_name
                
                if isinstance(encrypted_username, str):
                    encrypted_username = encrypted_username.encode()
                if isinstance(encrypted_password, str):
                    encrypted_password = encrypted_password.encode()
                
                decrypted_username = self.crypto.decrypt(encrypted_username)
                decrypted_password = self.crypto.decrypt(encrypted_password)
                
                self.show_account_details(account_id, decrypted_account, 
                                        decrypted_username, decrypted_password)
            else:
                messagebox.showwarning("Aviso", "Conta não encontrada.")
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao visualizar conta: {str(e)}")
    
    def show_account_details(self, account_id, account_name, username, password):
        detail_window = tk.Toplevel(self.root)
        detail_window.title(f"🔍 Detalhes - {account_name}")
        detail_window.geometry("400x300")
        detail_window.configure(bg='#2c3e50')
        detail_window.transient(self.root)
        detail_window.grab_set()
        
        main_frame = tk.Frame(detail_window, bg='#34495e', relief='raised', bd=2)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        title_label = tk.Label(main_frame, text=f"🔍 {account_name}",
                              font=('Arial', 14, 'bold'),
                              bg='#34495e', fg='#ecf0f1')
        title_label.pack(pady=(10, 20))
        
        info_frame = tk.Frame(main_frame, bg='#34495e')
        info_frame.pack(fill='x', padx=20)
        
        tk.Label(info_frame, text="👤 Usuário:",
                font=('Arial', 10, 'bold'),
                bg='#34495e', fg='#bdc3c7').pack(anchor='w')
        
        username_entry = tk.Entry(info_frame, font=('Arial', 10), width=40)
        username_entry.insert(0, username)
        username_entry.config(state='readonly')
        username_entry.pack(pady=(5, 15), fill='x')
        
        tk.Label(info_frame, text="🔑 Senha:",
                font=('Arial', 10, 'bold'),
                bg='#34495e', fg='#bdc3c7').pack(anchor='w')
        
        password_frame = tk.Frame(info_frame, bg='#34495e')
        password_frame.pack(fill='x', pady=(5, 15))
        
        password_entry = tk.Entry(password_frame, font=('Arial', 10), show='*')
        password_entry.insert(0, password)
        password_entry.config(state='readonly')
        password_entry.pack(side='left', fill='x', expand=True)
        
        show_password_var = tk.BooleanVar()
        show_password_check = tk.Checkbutton(password_frame, text="👁️",
                                           variable=show_password_var,
                                           bg='#34495e', fg='#ecf0f1',
                                           command=lambda: password_entry.config(
                                               show='' if show_password_var.get() else '*'))
        show_password_check.pack(side='right', padx=(5, 0))
        
        button_frame = tk.Frame(main_frame, bg='#34495e')
        button_frame.pack(pady=20)
        
        # Centralizando os botões
        button_container = tk.Frame(button_frame, bg='#34495e')
        button_container.pack(expand=True)
        
        copy_user_button = ttk.Button(button_container, text="📋 Copiar Usuário",
                                     style='Action.TButton',
                                     command=lambda: self.copy_to_clipboard(username))
        copy_user_button.pack(side='left', padx=5)
        
        copy_pass_button = ttk.Button(button_container, text="📋 Copiar Senha",
                                     style='Action.TButton',
                                     command=lambda: self.copy_to_clipboard(password))
        copy_pass_button.pack(side='left', padx=5)
        
        edit_button = ttk.Button(button_container, text="✏️ Editar",
                                style='Info.TButton',
                                command=lambda: [detail_window.destroy(),
                                               self.show_account_form(account_id, account_name, username, password)])
        edit_button.pack(side='left', padx=5)
        
        delete_button = ttk.Button(button_container, text="🗑️ Excluir",
                                  style='Danger.TButton',
                                  command=lambda: self.delete_account(account_name, detail_window))
        delete_button.pack(side='left', padx=5)
    
    def show_account_form(self, account_id=None, account_name="", username="", password=""):
        form_window = tk.Toplevel(self.root)
        title = "✏️ Editar Conta" if account_id else "➕ Adicionar Conta"
        form_window.title(title)
        form_window.geometry("450x400")
        form_window.configure(bg='#2c3e50')
        form_window.transient(self.root)
        form_window.grab_set()
        
        main_frame = tk.Frame(form_window, bg='#34495e', relief='raised', bd=2)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        title_label = tk.Label(main_frame, text=title,
                              font=('Arial', 14, 'bold'),
                              bg='#34495e', fg='#ecf0f1')
        title_label.pack(pady=(10, 20))
        
        form_frame = tk.Frame(main_frame, bg='#34495e')
        form_frame.pack(fill='x', padx=20)
        
        tk.Label(form_frame, text="🏢 Nome da Conta:",
                font=('Arial', 10, 'bold'),
                bg='#34495e', fg='#bdc3c7').pack(anchor='w')
        
        account_entry = tk.Entry(form_frame, font=('Arial', 10), width=40)
        account_entry.insert(0, account_name)
        account_entry.pack(pady=(5, 15), fill='x')
        
        tk.Label(form_frame, text="👤 Usuário:",
                font=('Arial', 10, 'bold'),
                bg='#34495e', fg='#bdc3c7').pack(anchor='w')
        
        username_entry = tk.Entry(form_frame, font=('Arial', 10), width=40)
        username_entry.insert(0, username)
        username_entry.pack(pady=(5, 15), fill='x')
        
        tk.Label(form_frame, text="🔑 Senha:",
                font=('Arial', 10, 'bold'),
                bg='#34495e', fg='#bdc3c7').pack(anchor='w')
        
        password_frame = tk.Frame(form_frame, bg='#34495e')
        password_frame.pack(fill='x', pady=(5, 15))
        
        password_entry = tk.Entry(password_frame, font=('Arial', 10), show='*')
        password_entry.insert(0, password)
        password_entry.pack(side='left', fill='x', expand=True)
        
        show_password_var = tk.BooleanVar()
        show_password_check = tk.Checkbutton(password_frame, text="👁️",
                                           variable=show_password_var,
                                           bg='#34495e', fg='#ecf0f1',
                                           command=lambda: password_entry.config(
                                               show='' if show_password_var.get() else '*'))
        show_password_check.pack(side='right', padx=(5, 0))
        
        button_frame = tk.Frame(main_frame, bg='#34495e')
        button_frame.pack(pady=20)
        
        # Centralizando os botões do formulário
        button_container = tk.Frame(button_frame, bg='#34495e')
        button_container.pack(expand=True)
        
        save_button = ttk.Button(button_container, text="💾 Salvar",
                                style='Success.TButton',
                                command=lambda: self.save_account(
                                    form_window, account_id,
                                    account_entry.get(),
                                    username_entry.get(),
                                    password_entry.get()))
        save_button.pack(side='left', padx=10)
        
        cancel_button = ttk.Button(button_container, text="❌ Cancelar",
                                  style='Form.TButton',
                                  command=form_window.destroy)
        cancel_button.pack(side='left', padx=10)
        
        if not account_name:
            account_entry.focus()
        elif not username:
            username_entry.focus()
        else:
            password_entry.focus()
    
    def save_account(self, window, account_id, account_name, username, password):
        if not account_name or not username or not password:
            messagebox.showerror("Erro", "Todos os campos são obrigatórios!")
            return
        
        try:
            encrypted_username = self.crypto.encrypt(username)
            encrypted_password = self.crypto.encrypt(password)
            
            if account_id:
                self.storage.update_account(account_id, encrypted_username, encrypted_password)
                messagebox.showinfo("Sucesso", "Conta atualizada com sucesso!")
            else:
                self.storage.add_account(account_name, encrypted_username, encrypted_password)
                messagebox.showinfo("Sucesso", "Conta adicionada com sucesso!")
            
            window.destroy()
            self.refresh_accounts()
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar conta: {str(e)}")
    
    def delete_account(self, account_name, detail_window):
        """Exclui uma conta com confirmação dupla e feedback detalhado."""
        # Primeira confirmação - Aviso inicial
        first_confirmation = messagebox.askyesno(
            "⚠️ Confirmar Exclusão",
            f"Você está prestes a excluir permanentemente a conta:\n\n"
            f"📋 Nome: {account_name}\n\n"
            f"⚠️ ATENÇÃO: Esta ação é IRREVERSÍVEL!\n"
            f"Todos os dados desta conta serão perdidos permanentemente.\n\n"
            f"Deseja continuar?",
            icon='warning'
        )
        
        if not first_confirmation:
            return
        
        # Segunda confirmação - Confirmação de segurança
        second_confirmation = messagebox.askyesno(
            "🔒 Confirmação Final de Segurança",
            f"ÚLTIMA CONFIRMAÇÃO:\n\n"
            f"Você tem ABSOLUTA CERTEZA de que deseja excluir\n"
            f"a conta '{account_name}' permanentemente?\n\n"
            f"🚨 Esta ação NÃO PODE ser desfeita!\n"
            f"🚨 Todos os dados serão PERDIDOS PARA SEMPRE!\n\n"
            f"Clique 'Sim' apenas se tiver certeza absoluta.",
            icon='error'
        )
        
        if not second_confirmation:
            messagebox.showinfo("✅ Operação Cancelada", 
                              "A exclusão foi cancelada com segurança.\n"
                              "Nenhum dado foi alterado.")
            return
        
        # Processo de exclusão com feedback
        try:
            # Mostrar feedback de processamento
            processing_msg = messagebox.showinfo("🔄 Processando", 
                                                "Excluindo conta...\n"
                                                "Por favor, aguarde.")
            
            # Executar a exclusão
            deletion_successful = self.storage.remove_account(account_name)
            
            if deletion_successful:
                # Confirmar exclusão bem-sucedida
                messagebox.showinfo("✅ Exclusão Concluída", 
                                  f"A conta '{account_name}' foi excluída com sucesso!\n\n"
                                  f"✓ Todos os dados foram removidos permanentemente\n"
                                  f"✓ A operação foi concluída com segurança")
                
                # Fechar janela de detalhes e atualizar lista
                detail_window.destroy()
                self.refresh_accounts()
                
            else:
                # Caso a exclusão falhe (conta não encontrada)
                messagebox.showwarning("⚠️ Conta Não Encontrada", 
                                     f"A conta '{account_name}' não foi encontrada no sistema.\n"
                                     f"Ela pode já ter sido excluída anteriormente.")
                detail_window.destroy()
                self.refresh_accounts()
                
        except Exception as e:
            # Tratamento de erros com detalhes
            error_msg = str(e)
            messagebox.showerror("❌ Erro na Exclusão", 
                               f"Ocorreu um erro ao tentar excluir a conta:\n\n"
                               f"🔍 Detalhes do erro: {error_msg}\n\n"
                               f"A conta NÃO foi excluída.\n"
                               f"Todos os dados permanecem seguros.\n\n"
                               f"Tente novamente ou contate o suporte se o problema persistir.")
            
            # Log do erro para debugging (opcional)
            print(f"Erro na exclusão da conta '{account_name}': {error_msg}")
    

    def copy_to_clipboard(self, text):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        messagebox.showinfo("Copiado", "Texto copiado para a área de transferência!")
    
    def logout(self):
        self.storage = None
        self.crypto = None
        self.show_login_screen()
    
    def run(self):
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (800 // 2)
        y = (self.root.winfo_screenheight() // 2) - (600 // 2)
        self.root.geometry(f"800x600+{x}+{y}")
        
        self.root.protocol("WM_DELETE_WINDOW", self.root.quit)
        self.root.mainloop()


if __name__ == "__main__":
    app = PasswordManagerGUI()
    app.run()