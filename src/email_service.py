# email_service.py CORREGIDO
import smtplib
from email.mime.text import MIMEText  # ← CORREGIDO: MIMEText
from email.mime.multipart import MIMEMultipart  # ← CORREGIDO: MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

class EmailService:
    def __init__(self):
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.sender_email = os.getenv('SENDER_EMAIL')
        self.sender_password = os.getenv('SENDER_PASSWORD')
        self.base_url = os.getenv('BASE_URL', 'http://localhost:5000')
    
    def send_password_recovery_email(self, recipient_email, token):
        """Enviar email de recuperación de contraseña"""
        subject = "Recuperación de Contraseña - Maratón"
        
        recovery_url = f"{self.base_url}/reset-password?token={token}"
        
        body = f"""
        <html>
        <body>
            <h2>Recuperación de Contraseña</h2>
            <p>Hemos recibido una solicitud para restablecer tu contraseña.</p>
            <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <p>Para restablecer tu contraseña, haz clic en el siguiente enlace:</p>
                <a href="{recovery_url}" style="background-color: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block;">
                    Restablecer Contraseña
                </a>
            </div>
            <p><strong>Este enlace expirará en 24 horas.</strong></p>
            <p>Si no solicitaste este cambio, puedes ignorar este mensaje.</p>
            <hr>
            <p><small>Comité Organizador del Maratón</small></p>
        </body>
        </html>
        """
        
        try:
            msg = MIMEMultipart()  # ← CORREGIDO
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'html'))  # ← CORREGIDO
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            return True
        except Exception as e:
            print(f"Error enviando email de recuperación: {e}")
            return False
    
    def send_registration_email(self, recipient_email, folio, participant_name):
        """Enviar email de confirmación con folio"""
        subject = "Confirmación de Registro - Maratón"
        
        body = f"""
        <html>
        <body>
            <h2>¡Registro Exitoso para el Maratón!</h2>
            <p>Estimado(a) <strong>{participant_name}</strong>,</p>
            <p>Su registro ha sido procesado exitosamente.</p>
            <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <h3>Detalles de su registro:</h3>
                <p><strong>Folio:</strong> <span style="font-size: 24px; color: #007bff;">{folio}</span></p>
                <p><strong>Estado:</strong> Pendiente de validación</p>
            </div>
            <p>Guarde este folio para cualquier consulta. El comité organizador revisará su comprobante de pago y le notificará cuando su registro sea aprobado.</p>
            <p>¡Gracias por registrarse!</p>
            <hr>
            <p><small>Comité Organizador del Maratón</small></p>
        </body>
        </html>
        """
        
        try:
            msg = MIMEMultipart()  # ← CORREGIDO
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'html'))  # ← CORREGIDO
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            return True
        except Exception as e:
            print(f"Error enviando email de registro: {e}")
            return False