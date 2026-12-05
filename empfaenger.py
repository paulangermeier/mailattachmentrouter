RECIPIENT_FIELD_TO = 1 # OlMailRecipientType.olTo

def get_addresses(all_recipients):
    """Erwartet Recipients-Collection des Mailitems (COM-Objekt).

    Zurückgegeben wird eine Liste von Adress-Strings. Es handelt sich
    um eine Liste von Rohdaten die nicht normalisiert werden.

    Berücksichtigt werden nach R9 nur Empfänger aus dem An-Feld,
    CC/BCC wird ignoriert.
    Nach R10.1 ist eine Weiche eingebaut, die Exchange-User identifiziert
    und den Adress-String über PrimarySmtpAddress zurückgibt. Bei nicht
    Exchange-Usern wird der Adress-String über Recipient.Address zurückgegeben.

    Im Falle eines Mailitems, das ein leeres An-Feld hat, wird eine leere Liste
    zurückgegeben.
    """
    addresses = []
    for recipient in all_recipients:
        if recipient.Type == RECIPIENT_FIELD_TO:
            exchange_user = recipient.AddressEntry.GetExchangeUser()
            if exchange_user is not None:
                addresses.append(exchange_user.PrimarySmtpAddress)
            else:
                addresses.append(recipient.Address)
    return addresses

IGNORED_DOMAINS = {
    'tga-consulting.ag', # eigene Domain
    'tga-consulting.de', # eigene alte Domain, wird noch sporadisch verwendet
    'softbox.de' # IT-Dienstleister
}

def get_target_domains(addresses, ignored_domains):
    """Erwartet Liste von Adress-Strings (addresses) und eine Sammlung von
    Domains, deren Empfänger nie Ablageziel sind (ignored_domains).

    Zurückgegeben wird ein Set mit den Domains der Ablageziele, kleingeschrieben
    und ohne Duplikate (R13).

    Ignoriert werden Adresseon ohne '@', mit leerer Domain oder mit mehreren
    '@' ohne eine Meldung (R10.2).
    Die Domain wird aus dem Teil nach dem '@' in Kleinbuchstaben generiert (R10.3).
    Ignorierliste (R10.4): Vergleich unabhängig von Groß-/Kleinschreibung, beide
    Seiten werden normalisiert. Die Schreibweise der übergebenen Liste ist damit
    egal.

    Leerer Fall: keine Eingabe oder kein Ablageziel → leeres Set (die Entscheidung
    trifft das Hauptprogramm, R14).
    """
    normalized_ignored_domains = {domain.lower() for domain in ignored_domains}
    target_domains = set()
    for address in addresses: 
        if '@' not in address: 
            continue
        split_address = address.split('@', 1)
        domain = split_address[1].lower()
        if domain == '' or '@' in domain:
            # Ungültige Adresse (leere Domain oder mehrere '@): kein eindeutiges
            # Unternehmen ableitbar. Nicht raten, sondern überspringen (G2).
            continue
        if domain in normalized_ignored_domains: 
            continue
        target_domains.add(domain)
    return target_domains