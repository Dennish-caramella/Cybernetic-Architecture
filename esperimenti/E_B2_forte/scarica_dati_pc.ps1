# Prova E: scarica i dati del Comune in Desktop\TESI\dati_prova_E e controlla gli hash.
# Uso: tasto destro sul file > "Esegui con PowerShell" (oppure: powershell -ExecutionPolicy Bypass -File scarica_dati_pc.ps1)
$dir = Join-Path ([Environment]::GetFolderPath("Desktop")) "TESI\dati_prova_E\P_popolazione_raw"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$file = @(
  @("ds139.zip", "https://dati.comune.milano.it/dataset/cf6253d4-923b-4f1f-a649-f6e65fc7a45f/resource/8a03701c-c22a-41e7-8238-9872a4f617e3/download/ds139_popolazione_famiglie_tipologia_quartiere_2007_2021.zip", "2bace76492fc862f5ea9266488431bb04b7e541ae807405d56f43952cf85f0e6"),
  @("ds1441.zip", "https://dati.comune.milano.it/dataset/b0be8c6b-0fa9-4e58-b424-702f295df74a/resource/9d311de2-a5d4-415e-89a6-900485221489/download/ds1441_popolazione_famiglie_tipologia_quartiere.zip", "f5da7b1499e07ebc4d9e658e9c502df66084fecc47b904698b6fcd6e36193349"),
  @("ds1457_titolo.csv", "https://dati.comune.milano.it/dataset/f3ce7d68-9ac4-49fe-8e88-4ef57f5dab12/resource/0f068b4e-5439-401e-8d42-80f799758f4f/download/titolo_di_godimento_dellabitazione.csv", "c6fdbcaaae05a260efcaba35fbaf52c1c337853d6d128807fe3bed0f97fdd829"),
  @("ds205.csv", "https://dati.comune.milano.it/dataset/fcddb7d2-b106-48f5-9a2a-64d3136621dc/resource/084457a7-ec4b-4a6b-b463-d8ab53c64fbb/download/ds205_dati_quartieri_2011_2024_.csv", "08c5a5768aebd88c212fcda0ba68dc9fa816ef84de3bb9148c5d2e02b44ef81f"),
  @("ds234_mmg.geojson", "https://dati.comune.milano.it/dataset/7d504606-c770-4f95-a003-d166dcbcce44/resource/38a68a0c-a203-4729-b383-b842d6d6e75c/download/20261119_mmg_final.geojson", "dae3554353e20873f35a4aadd71c4ec7dd571d10e846324052676c4dc6b893d7"),
  @("ds2841_confine.geojson", "https://dati.comune.milano.it/dataset/e75d91fa-eca6-4ee5-b96e-08bcdbb8d6f0/resource/f56cb432-83e6-48de-ae30-d39b4be61e85/download/confine_comune_milano_layer_0_confine_comune_milano.geojson", "7417f88f3e584b690e4d3a0426e42fced44a5846175967b19444ca267a0f3ec1"),
  @("ds3014_infanzia.geojson", "https://dati.comune.milano.it/dataset/f7c744ab-0b92-450f-a76c-536e86a78b30/resource/bcc976ce-c366-4eff-bf86-863d7e5a1b0c/download/ds3014_dst_an_statistica_totale_scuola-dellinfanzia_2025-2026.geojson", "e9b7a92ea60986823dbd0a99eb461fef7051ea2121165f5157f9352ba2da0545"),
  @("ds3015_primarie.geojson", "https://dati.comune.milano.it/dataset/79d639c5-f833-47de-b05f-3a6e3f9dc79e/resource/2ae4d976-eefb-4c0c-a973-62bb6ad15147/download/ds3015_dst_an_statistica_totale_scuola-primaria_2025-2026.geojson", "07170ee9e190d4b3d1aed14f7a78f356d148a1e2c3f475f32e9cb4afa6cc629d"),
  @("ds3016_sec1.geojson", "https://dati.comune.milano.it/dataset/83b9bdc0-6a9a-4f88-9825-50259747de6c/resource/378f2d8a-1011-4f2e-939f-cb84019cc692/download/ds3016_dst_an_statistica_totale_scuola-secondaria_2025-2026.geojson", "d48aae6db6b9de16d68b9a38f9ee0dc9d444706b686b325801db1a37bf6949c4"),
  @("ds3023_zone_omi.geojson", "https://dati.comune.milano.it/dataset/02d8344e-9d79-4048-99bc-a5fbbd68e846/resource/ad93f018-fa80-4b6f-844f-e07936db1b94/download/zone_omi_2025_2.geojson", "656a1e1112ac08345bfa4c166ad27654c2721f9ee4ab2764658b0f153841edc5"),
  @("ds3024_omi_loc.csv", "https://dati.comune.milano.it/dataset/cac75735-6fee-4e46-813f-dc1a43c02b8e/resource/2b37b0fc-e7b5-4ba2-bd8b-073c987f19bf/download/quotazioni_omi_locazione_2025_2.csv", "588850f7745bfcdb680fe9d66007728493a8db74e52e2c43d195cc40c24c48be"),
  @("ds390.zip", "https://dati.comune.milano.it/dataset/1d2cbc7c-e9ee-4ef3-9047-cc346cb3c0f9/resource/590fd7ea-58c6-4815-abcd-2716a52372ea/download/ds390_popolazione_pendolari_movimenti_interni_sezione_censimento_origine_destinazione_2011c.zip", "c92b40cb7759eb7c049be5ba336e5e1393d2763269d41cb9f74f728a30fe098d"),
  @("ds391.zip", "https://dati.comune.milano.it/dataset/a22d2323-ef6c-4bd4-bf59-7d0a51d889c3/resource/ac56edbf-dde1-418f-af46-b7be73573f69/download/ds391_popolazione_pendolari_in_uscita_ezione_censimento_origine_destinazione_2011c.zip", "3efc302b103957b6b4daf95b28924ecd45a2a57dd295512537b19a92022dedd1"),
  @("ds47_nidi.geojson", "https://dati.comune.milano.it/dataset/443d69ac-8487-4707-b18b-04269a880a7e/resource/a91230b8-0307-447d-bec3-9e8af2f3e426/download/ds47_nidi_infanzia.geojson", "2f78d6d466c882735a57ee3ec1981d85c59a82d7f9ba853aaba918f88337d0de"),
  @("ds634_civici.zip", "https://dati.comune.milano.it/dataset/5c6519f6-6d26-41c9-b53b-6106e08d1b90/resource/533b4e63-3d78-4bb5-aeb4-6c5f648f7f21/download/ds634_civici_coordinategeografiche_20261001_final_csv.zip", "dee20ba6dbef0b8315220df5223491f27606e588172509e56817ad4189a9247c"),
  @("ds71.csv", "https://dati.comune.milano.it/dataset/94db49f1-464c-4365-979f-d6e0df2b0ad7/resource/62071744-45e8-4dd4-9aa4-da480e4a87e2/download/ds71_mov_pop-1880-2024.csv", "b171c2dcf948a5641f87b5851535fe3d7b573fc14c039d33fb0eefcb135dff54"),
  @("ds752_2024_25.csv", "https://dati.comune.milano.it/dataset/b0d96b3a-b1d3-4583-8a4d-d33571903c99/resource/288a03b7-2bf9-42db-9e3d-81250f152ff4/download/ds752_iscritti_anno_accademico_2024-25.csv", "27758dc8aa9fa88bdc7c06089369f80b5792cc073c8a0e5cfcd50da134a85bf4"),
  @("ds78_sec2.geojson", "https://dati.comune.milano.it/dataset/5b4aee8b-8e80-447b-ac91-623544e1c654/resource/a1fa4ea2-31bb-4725-9ca3-89ef0f03a8c8/download/ds78_scuolesecondariesecondogrado_final.geojson", "900c05109b6302e1100cf0c20adc3e07896ee378c0c02234bb0b1cfe7860889c"),
  @("ds94_atenei.geojson", "https://dati.comune.milano.it/dataset/8c3f8110-aecd-48c0-b707-52785eb5bf46/resource/0dbaf2ad-c935-4413-b33e-2664e78b66d4/download/ds94_universita__final.geojson", "4e86f203614f5bb1ee2d5eb573fc37175f53a2ac5263e3f04d3f11eed534cc42"),
  @("ds964_nil.geojson", "https://dati.comune.milano.it/dataset/e8e765fc-d882-40b8-95d8-16ff3d39eb7c/resource/9c4e0776-56fc-4f3d-8a90-f4992a3be426/download/ds964_nil_wm.geojson", "780dfb9b3d18b11fd905e53c7faf634c2fdde76d057362da47e41505b66ccd4d"),
  @("ds98_sezioni2011.geojson", "https://dati.comune.milano.it/dataset/fc445f33-c94a-4332-9555-5b7568a44192/resource/d75587b9-2d4d-4a32-b297-d08635a88b79/download/sezioni_censimento_2011.geojson", "e8c73322f4feff044a31b3856d7e4f8fbe8585d341e8e09634adbcd158c36a6e")
)
$ok = 0
foreach ($f in $file) {
  $out = Join-Path $dir $f[0]
  try { Invoke-WebRequest -Uri $f[1] -OutFile $out -UseBasicParsing } catch { Write-Host "ERRORE download $($f[0]): $_"; continue }
  $h = (Get-FileHash $out -Algorithm SHA256).Hash.ToLower()
  if ($h -eq $f[2]) { $ok++; Write-Host "ok      $($f[0])" } else { Write-Host "CAMBIATO $($f[0]) (hash $h)" }
}
Write-Host "$ok file su $($file.Count) con l'hash atteso. Cartella: $dir"
Read-Host "Premi Invio per chiudere"
