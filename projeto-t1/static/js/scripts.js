// ============================================================
// scripts.js — PetShop Fatec Dark Premium
// Sidebar toggle, toasts, modal, senha, validação
// ============================================================

document.addEventListener('DOMContentLoaded', function () {

    // ============================================================
    // 1. Sidebar Toggle (Mobile)
    // ============================================================
    const sidebar = document.getElementById('sidebar');
    const sidebarToggle = document.getElementById('sidebar-toggle');
    const sidebarOverlay = document.getElementById('sidebar-overlay');

    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', function () {
            sidebar.classList.toggle('open');
            if (sidebarOverlay) sidebarOverlay.classList.toggle('active');
            document.body.style.overflow = sidebar.classList.contains('open') ? 'hidden' : '';
        });
    }

    if (sidebarOverlay) {
        sidebarOverlay.addEventListener('click', function () {
            sidebar.classList.remove('open');
            sidebarOverlay.classList.remove('active');
            document.body.style.overflow = '';
        });
    }

    // ============================================================
    // 2. Toast Notification System
    // ============================================================
    const toastContainer = document.getElementById('toast-container');
    const flashMessages = document.querySelectorAll('.flash-msg');

    function criarToast(mensagem, categoria) {
        if (!toastContainer) return;

        const icones = {
            success: 'bi-check-circle-fill',
            danger: 'bi-x-circle-fill',
            info: 'bi-info-circle-fill',
            warning: 'bi-exclamation-triangle-fill'
        };

        const icone = icones[categoria] || icones.info;

        const toast = document.createElement('div');
        toast.className = 'toast-custom toast-' + categoria;
        toast.innerHTML =
            '<i class="bi ' + icone + ' toast-icon"></i>' +
            '<span class="toast-msg">' + mensagem + '</span>' +
            '<button class="toast-close" aria-label="Fechar">' +
            '<i class="bi bi-x-lg"></i>' +
            '</button>' +
            '<div class="toast-progress"></div>';

        toastContainer.appendChild(toast);

        toast.querySelector('.toast-close').addEventListener('click', function () {
            fecharToast(toast);
        });

        setTimeout(function () {
            fecharToast(toast);
        }, 5000);
    }

    function fecharToast(toast) {
        if (toast.classList.contains('toast-out')) return;
        toast.classList.add('toast-out');
        setTimeout(function () {
            toast.remove();
        }, 350);
    }

    flashMessages.forEach(function (msg) {
        var categoria = msg.getAttribute('data-category');
        var mensagem = msg.getAttribute('data-message');
        criarToast(mensagem, categoria);
    });


    // ============================================================
    // 3. Custom Delete Modal
    // ============================================================
    const modalOverlay = document.getElementById('modal-excluir');
    const modalNome = document.getElementById('modal-nome');
    const btnCancelar = document.getElementById('modal-cancelar');
    const btnConfirmar = document.getElementById('modal-confirmar');
    let linhaParaExcluir = null;

    const botoesExcluir = document.querySelectorAll('.btn-excluir');

    botoesExcluir.forEach(function (botao) {
        botao.addEventListener('click', function () {
            const linha = this.closest('tr');
            const nomeRegistro = linha ? linha.cells[1].textContent.trim() : 'este registro';

            linhaParaExcluir = linha;

            if (modalNome) {
                modalNome.textContent = '"' + nomeRegistro + '"';
            }

            if (modalOverlay) {
                modalOverlay.classList.add('active');
                document.body.style.overflow = 'hidden';
            }
        });
    });

    if (btnCancelar) {
        btnCancelar.addEventListener('click', function () {
            fecharModal();
        });
    }

    if (modalOverlay) {
        modalOverlay.addEventListener('click', function (e) {
            if (e.target === modalOverlay) {
                fecharModal();
            }
        });
    }

    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            if (modalOverlay && modalOverlay.classList.contains('active')) {
                fecharModal();
            }
            if (sidebar && sidebar.classList.contains('open')) {
                sidebar.classList.remove('open');
                if (sidebarOverlay) sidebarOverlay.classList.remove('active');
                document.body.style.overflow = '';
            }
        }
    });

    if (btnConfirmar) {
        btnConfirmar.addEventListener('click', function () {
            if (linhaParaExcluir) {
                linhaParaExcluir.style.transition = 'all 0.4s ease';
                linhaParaExcluir.style.opacity = '0';
                linhaParaExcluir.style.transform = 'translateX(-30px)';

                const nomeRegistro = linhaParaExcluir.cells[1].textContent.trim();

                setTimeout(function () {
                    linhaParaExcluir.remove();
                    linhaParaExcluir = null;
                }, 400);

                criarToast('Registro "' + nomeRegistro + '" excluído com sucesso!', 'success');
            }

            fecharModal();
        });
    }

    function fecharModal() {
        if (modalOverlay) {
            modalOverlay.classList.remove('active');
            document.body.style.overflow = '';
        }
        linhaParaExcluir = null;
    }


    // ============================================================
    // 4. Password Strength Indicator
    // ============================================================
    const campoSenha = document.getElementById('senha');
    const barraForca = document.getElementById('barra-forca');
    const textoForca = document.getElementById('texto-forca');

    if (campoSenha && barraForca && textoForca) {
        campoSenha.addEventListener('input', function () {
            const senha = this.value;
            let forca = 0;
            let mensagem = '';
            let cor = '';
            let icone = '';

            if (senha.length >= 4) forca += 1;
            if (senha.length >= 8) forca += 1;
            if (/[a-z]/.test(senha) && /[A-Z]/.test(senha)) forca += 1;
            if (/\d/.test(senha)) forca += 1;
            if (/[!@#$%^&*(),.?":{}|<>]/.test(senha)) forca += 1;

            if (senha.length === 0) {
                mensagem = '';
                cor = '';
                barraForca.style.width = '0%';
            } else if (forca <= 1) {
                icone = '<i class="bi bi-shield-x"></i>';
                mensagem = icone + ' Senha fraca';
                cor = 'hsl(0, 80%, 60%)';
                barraForca.style.width = '20%';
            } else if (forca <= 2) {
                icone = '<i class="bi bi-shield-exclamation"></i>';
                mensagem = icone + ' Senha razoável';
                cor = 'hsl(24, 100%, 55%)';
                barraForca.style.width = '40%';
            } else if (forca <= 3) {
                icone = '<i class="bi bi-shield"></i>';
                mensagem = icone + ' Senha média';
                cor = 'hsl(45, 100%, 50%)';
                barraForca.style.width = '60%';
            } else if (forca <= 4) {
                icone = '<i class="bi bi-shield-check"></i>';
                mensagem = icone + ' Senha forte';
                cor = 'hsl(152, 70%, 50%)';
                barraForca.style.width = '80%';
            } else {
                icone = '<i class="bi bi-shield-fill-check"></i>';
                mensagem = icone + ' Senha muito forte!';
                cor = 'hsl(152, 70%, 40%)';
                barraForca.style.width = '100%';
            }

            barraForca.style.backgroundColor = cor;
            textoForca.innerHTML = mensagem;
            textoForca.style.color = cor;
        });
    }


    // ============================================================
    // 5. Password Confirmation Validation
    // ============================================================
    const campoConfirmar = document.getElementById('confirmar_senha');
    const mensagemConfirmacao = document.getElementById('mensagem-confirmacao');

    if (campoConfirmar && campoSenha && mensagemConfirmacao) {
        campoConfirmar.addEventListener('input', function () {
            const senha = campoSenha.value;
            const confirmacao = this.value;

            if (confirmacao.length === 0) {
                mensagemConfirmacao.innerHTML = '';
                this.style.borderColor = '';
            } else if (senha === confirmacao) {
                mensagemConfirmacao.innerHTML = '<i class="bi bi-check-circle-fill me-1"></i> As senhas coincidem!';
                mensagemConfirmacao.style.color = 'hsl(152, 70%, 50%)';
                this.style.borderColor = 'hsl(152, 70%, 50%)';
            } else {
                mensagemConfirmacao.innerHTML = '<i class="bi bi-x-circle-fill me-1"></i> As senhas não coincidem.';
                mensagemConfirmacao.style.color = 'hsl(0, 80%, 60%)';
                this.style.borderColor = 'hsl(0, 80%, 60%)';
            }
        });
    }


    // ============================================================
    // 6. Form Loading Spinner
    // ============================================================
    const formularios = document.querySelectorAll('form[id^="form-"]');

    formularios.forEach(function (form) {
        form.addEventListener('submit', function () {
            const botaoSubmit = form.querySelector('button[type="submit"]');
            if (botaoSubmit) {
                botaoSubmit.classList.add('btn-loading');
                botaoSubmit.disabled = true;
            }
        });
    });

    // ============================================================
    // 7. Scroll Reveal Animation
    // ============================================================
    const revealElements = document.querySelectorAll('.feature-card, .diff-item, .glass-card');

    if ('IntersectionObserver' in window && revealElements.length > 0) {
        const observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1 });

        revealElements.forEach(function (el) {
            el.style.opacity = '0';
            el.style.transform = 'translateY(20px)';
            el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
            observer.observe(el);
        });
    }

});
