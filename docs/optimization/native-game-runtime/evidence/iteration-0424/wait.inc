 strcat(source,"a startscriptedanim(\"act\",(1,2,3),(4,5,6),%training_moody_waving_Imuphere,\"normal\",%body);"
 "a waittill(\"act\",mark); if(mark!=\"end\"){zero=0;bad=1/zero;}");
 if(scenario==67)strcat(source,"a waittill(\"act\",other); if(other!=\"end\"){zero=0;bad=1/zero;}");
 if(scenario==68)strcat(source,"a stopanimscripted();");
 if(scenario==69)strcat(source,"a startscriptedanim(\"again\",(9,2,3),(4,5,6),%training_moody_waving_Imuphere,\"normal\",%body);");
 strcat(source,"wait 0.05;");
