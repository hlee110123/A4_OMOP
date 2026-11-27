.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths()))
library(DataQualityDashboard)
cd <- DatabaseConnector::createConnectionDetails(dbms="postgresql",
  server=paste0(Sys.getenv("PGHOST"),"/",Sys.getenv("PGTARGET_DB")), port=5432,
  user=Sys.getenv("PGUSER"), password=Sys.getenv("PGPASSWORD"),
  extraSettings="sslmode=require", pathToDriver=Sys.getenv("DATABASECONNECTOR_JAR_FOLDER"))
out <- Sys.getenv("DQD_OUT")
res <- executeDqChecks(connectionDetails=cd, cdmDatabaseSchema="dbo", resultsDatabaseSchema="res",
  vocabDatabaseSchema="dbo", cdmSourceName="A4_LEARN", cdmVersion="5.4", numThreads=3,
  sqlOnly=FALSE, outputFolder=out, outputFile="dqd_a4_learn_2026-11-26.json",
  verboseMode=FALSE, writeToTable=FALSE, writeToCsv=TRUE, csvFile="dqd_a4_learn_2026-11-26.csv",
  checkLevels=c("TABLE","FIELD","CONCEPT"))
cat("DQD DONE\n"); print(res$Overview)
