import "pe"

rule AsyncRAT_NET_Strings
{
    meta:
        description = "Detects .NET PE files containing strings commonly observed in AsyncRAT builds."
        author = "AsyncRAT Detection Pack"
        date = "2026-12-06"
        reference = "https://github.com/abuse-ch/malwarebazaar"
        sample = "06899071233d61009a64c726a4523aa13d81c2517a0486cc99ac5931837008e5"
        status = "experimental"
        confidence = "medium"
        license = "MIT"

    strings:
        $a1 = "AsyncRAT" ascii wide nocase
        $a2 = "Client.Algorithm.Aes256" ascii wide
        $a3 = "Client.Algorithm.Sha256" ascii wide
        $a4 = "Handle_Packet" ascii wide
        $a5 = "Client.Connection" ascii wide

    condition:
        pe.is_pe and
        pe.imports("mscoree.dll", "_CorExeMain") and
        filesize < 10MB and
        2 of ($a*)
}
