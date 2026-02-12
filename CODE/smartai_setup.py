import pandas as pd
import numpy as np
from tqdm import tqdm
from pathlib import Path
import sys
import random
import configparser
import argparse
from datetime import datetime

# functions
def updateConfig(configFile, updatedDataLoc, saveBackupConfig=False):
    cfg = configparser.ConfigParser()
    cfg.read(configFile)
    if saveBackupConfig:
        ts = datetime.now()
        ts_string = ts.strftime("%d%m%Y_%H%M%S")
        cfgCopy = configFile + "." + ts_string +  ".bk"
        with open(cfgCopy, "w") as fWrite:
            cfg.write(fWrite)
        print(f"saved backup copy as {cfgCopy}")
    cfg.set('data', 'loc', updatedDataLoc)
    with open(configFile, "w") as fWrite:
        cfg.write(fWrite)

# functions
def createIndex(df, c):
    # ASSUMES that df is sorted!!
    idList = df[c].tolist()
    itmPrev = idList[0]
    mappedIndices = []
    for idx, val in tqdm(enumerate(idList)):
        if val == itmPrev:
            continue
        else:
            if not mappedIndices:
                mappedIndices.append((0, itmPrev))
                mappedIndices.append((idx, val))
                itmPrev = val
            else:
                mappedIndices.append((idx, val))
                itmPrev = val
    if len(mappedIndices) == 0:
        print(f"length of mapped indices is 0, assuming all from the same Encounter.")
        mappedIndices.append((0, itmPrev))
    return mappedIndices

def formatting_workflow(mIndices, df, outpath_prefix):
    outList = []
    for idx in tqdm(range(len(mIndices))):
        tmp = None
        n = mIndices[idx][1]
        n = n.split('.')[0]
        n = n + ".smartai.txt"
        if idx == len(mIndices)-1:
            tmp = df.iloc[mIndices[idx][0]:,]
        else:
            startIdx = mIndices[idx][0]
            stopIdx = mIndices[idx+1][0]
            tmp = df.iloc[startIdx:stopIdx,]
        tmp = tmp.copy()
        list_CUIs = tmp["CUI"].tolist()
        if len(list_CUIs) < 1:
            print("No CUIs detected for ")
            print(mIndices[idx])
            print("Skipping")
            continue
        if not outpath_prefix.endswith("/"):
            outpath_prefix += "/"
        outPath = outpath_prefix + str(n)
        outString = ""
        try:
             outString = ' '.join(list_CUIs)
        except TypeError as e:
            print(f"Error with CUI parsing at index {mIndices[idx]}, skipping\n")
            print(f"Error text: {e}")
            print(list_CUIs[620:626])
            continue
        outList.append((outPath, outString))
        with open(outPath, 'w') as fWrite:
            fWrite.write(outString)
    return outList

def setup_for_smartai(configFile, updatedDataLoc, cuiCSV, csvSep="|", encID="Encounter_ID", noteID="NOTE_ID", startCol="Start", saveBackupConfig=False, ts_col="Timestamp"):
    # update SMARTAI config
    updateConfig(configFile, updatedDataLoc, saveBackupConfig=saveBackupConfig)
    # format flatfile for SMARTAI
    df = None
    try:
        df = pd.read_csv(cuiCSV, sep=csvSep)
    except FileNotFoundError:
        print(f"Error, unable to locate the file {cuiCSV}\nExiting now.")
        return False
    # check for provided columns
    try:
        df[[encID]]
    except KeyError:
        print(f"Error, the provided CSV file {cuiCSV} does not have the column {encID}")
        print(list(df))
        print("Exiting now.")
        return False
    try:
        df[[noteID]]
    except KeyError:
        print(f"Error, the provided CSV file {cuiCSV} does not have the column {noteID}")
        print(list(df))
        print("Exiting now.")
        return False
    try:
        df[[startCol]]
    except KeyError:
        print(f"Error, the provided CSV file {cuiCSV} does not have the Start column.\nThis is an internal error, or you changed the startCol value when you should not have done so.")
        print(list(df))
        print("Exiting now.")
        return False

    try:
        df[[ts_col]]
    except KeyError:
        print(f"Error, the provided CSV file {cuiCSV} does not have the column {ts_col}")
        print(list(df))
        print("Exiting now.")
        return False

    print("Removing all rows with 'nan' for CUIs")
    df = df.dropna(subset=['CUI'])
    df = df.copy()

    # create output directory
    if Path(updatedDataLoc).exists():
        print(f"Warning, the provided location for SMARTAI input: {updatedDataLoc} already exists.\nThis may lead to unexpected results.")
    Path(updatedDataLoc).mkdir(parents=True, exist_ok=True)
    df_sorted = df.sort_values(by=[encID,ts_col,noteID,startCol])
    mIndices = createIndex(df_sorted, encID)
    tmp = formatting_workflow(mIndices, df_sorted, updatedDataLoc)

    return True

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config_file", "-c", help="config file for SMARTAI", nargs="?", const="/code/CODE/config.cfg", default="/code/CODE/config.cfg")
    parser.add_argument("--data_dir", "-d", help="location to write formatted files for input for SMARTAI, **must** be the full path", nargs="?", const="/code/CODE/inputDir", default="/code/CODE/inputDir")
    parser.add_argument("--input_csv", "-f", help="input text file with CUIs", required=True)
    parser.add_argument("--input_sep", help="delimiter for input file", nargs="?", const="|", default="|")
    parser.add_argument("--enc_id_field", "-e", help="column in input file that has the encounter ID", required=True)
    parser.add_argument("--note_id_field", "-n", help="column in input file that has the note ID", required=True)
    parser.add_argument("--start_col", help="start column in input file, do not modify this unless you know what you are doing", nargs="?", default="Start", const="Start")
    parser.add_argument("--timestamp", "-t", help="timestamp or equivalent column like 'Note_Creation_Time'", required=True)
    parser.add_argument("--save_backup_config", help="boolean whether to save a SMARTAI backup config file, default is False", nargs="?", const="False", default="False", choices=["True", "False"])
    args = parser.parse_args()

    configFile = args.config_file
    updatedDataLoc = args.data_dir
    cuiCSV = args.input_csv
    csvSep = str(args.input_sep)
    encID = str(args.enc_id_field)
    noteID = str(args.note_id_field)
    startCol = str(args.start_col)
    ts_col = str(args.timestamp)
    saveBackupConfig = False
    if args.save_backup_config == "True":
        saveBackupConfig = True

    print(f"Using arguments:\nconfigFile: {configFile}\nupdatedDataLoc: {updatedDataLoc}")
    print(f"cuiCSV: {cuiCSV}\ncsvSep: {csvSep}\nencID: {encID}")
    print(f"noteID: {noteID}\nstartCol: {startCol}\nsaveBackupConfig: {saveBackupConfig}")

    boolResult = setup_for_smartai(configFile=configFile, updatedDataLoc=updatedDataLoc, cuiCSV=cuiCSV, csvSep=csvSep, encID=encID, noteID=noteID, startCol=startCol, saveBackupConfig=saveBackupConfig, ts_col=ts_col)
    if boolResult:
        print("Job done")
    else:
        print("Encountered Errors")

if __name__ == '__main__':
    main()
