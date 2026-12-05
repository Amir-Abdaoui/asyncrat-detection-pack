rule AsyncRAT_JS_Loader_Indicators
{
    meta:
        description = "Detects JavaScript or HTA loader indicators often used in AsyncRAT delivery chains."
        author = "AsyncRAT Detection Pack"
        date = "2026-12-06"
        reference = "https://attack.mitre.org/techniques/T1059/005/"
        status = "experimental"
        confidence = "low"
        license = "MIT"

    strings:
        $a1 = "ActiveXObject" ascii wide nocase
        $a2 = "WScript.Shell" ascii wide nocase
        $a3 = "MSXML2.XMLHTTP" ascii wide nocase
        $a4 = "fromCharCode" ascii wide nocase
        $a5 = "AsyncRAT" ascii wide nocase
        $a6 = "eval(" ascii wide nocase

    condition:
        filesize < 1MB and
        3 of them
}
