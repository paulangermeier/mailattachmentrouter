from empfaenger import get_addresses, get_target_domains
from testhilfen import find_test_mail
import config
import win32com.client

outlook = win32com.client.Dispatch('Outlook.Application')
namespace = outlook.GetNamespace('MAPI')
folder = namespace.Folders(config.MAILBOX_NAME).Folders(config.FIXTURE_FOLDER_NAME)
items = folder.Items

address_cases = [
    ('FX07', ['Paul.Angermeier@tga-consulting.ag', 'max.mustermann@example.com', 'huber@sanitaer.example']),
    ('FX08', ['Paul.Angermeier@tga-consulting.ag', 'maximiliane.musterfrau@example.com']),
    ('FX09', ['Paul.Angermeier@tga-consulting.ag', 'maier@rlt-maier.example']),
    ('FX10', ['maier@rlt-maier.example'])
]

for eingabe, sollwert in address_cases: 
    mail_item = find_test_mail(items, eingabe)
    istwert = get_addresses(mail_item.Recipients)
    assert sorted(istwert) == sorted(sollwert), f'\n Eingabe: {eingabe!r} \n Ist: {istwert!r} \n Soll: {sollwert!r}'

domain_cases = [
    (['Paul.Angermeier@tga-consulting.ag', 'steffen.hoelle@tga-consulting.ag'], set()),
    ([], set() ),
    (['Paul.Angermeier@TGA-Consulting.ag', 'max.mustermann@example.com', 'maximiliane.mustermann@example.com', 'huber@sanitaer.example'], {'example.com', 'sanitaer.example'}),
    (['paul.angermeier@TGA-consulting.ag', 'thomas.kulle@tga-consulting.de', 'maier@rlt-maier.example', 'ticket@softbox.de'], {'rlt-maier.example'}),
    (['max.mustermann@example.com', 'huber@sanitaer.example', 'maier@rlt-maier.example', 'Jonas Klatte'], {'example.com', 'sanitaer.example', 'rlt-maier.example'}),
    (['paul.angermeier@tga-consulting.ag', 'huber@sanitaer.example', 'Jonas Klatte', 'next@'], {'sanitaer.example'}),
    (['paul.angermeier@tga-consulting.ag', 'huber@sanitaer.example', 'Jonas Klatte', '@next@'], {'sanitaer.example'})
]

IGNORED_TEST_DOMAINS = {
    'tga-consulting.ag', # eigene Domain
    'tga-consulting.de', # eigene alte Domain, wird noch sporadisch verwendet
    'Softbox.de' # IT-Dienstleister
}

for eingabe, sollwert in domain_cases:
    istwert = get_target_domains(eingabe, IGNORED_TEST_DOMAINS)
    assert istwert == sollwert, f'\n Eingabe: {eingabe!r} \n Ist: {istwert!r} \n Soll: {sollwert!r}'